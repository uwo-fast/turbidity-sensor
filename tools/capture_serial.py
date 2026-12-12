#!/usr/bin/env python3
"""Capture the Arduino example's CSV log from a serial port to a file.

On Linux and macOS it uses the standard library only (POSIX termios). On Windows, which has no
termios, it needs pyserial (`pip install pyserial`), and the port is a name such as COM3. Opening
the port pulses DTR, which resets an Arduino with auto-reset, so the capture starts from the CSV
header. Anything received before the header is discarded, and a final line cut off mid-transfer is
dropped, so the file always replays through turbidity_stream. The output file is opened only once
the header has arrived: a capture that fails before then leaves an existing file as it was.
"""
import argparse
import errno
import os
import struct
import sys
import time

try:
    import fcntl
    import select
    import termios
    import tty
except ImportError:  # Windows
    termios = None

BAUDS = (9600, 19200, 38400, 57600, 115200)
HEADER_PREFIX = "timestamp_ms,"
RESET_PULSE_S = 0.1
READ_TIMEOUT_S = 0.2


def open_port(path, baud):
    fd = os.open(path, os.O_RDWR | os.O_NOCTTY)
    tty.setraw(fd)
    attributes = termios.tcgetattr(fd)
    attributes[4] = attributes[5] = getattr(termios, f"B{baud}")
    termios.tcsetattr(fd, termios.TCSANOW, attributes)
    pulse_dtr(fd)
    termios.tcflush(fd, termios.TCIFLUSH)
    return fd


def pulse_dtr(fd):
    """Drops DTR and raises it again, so the board resets even if DTR was already up when the port
    opened (left up by another program). A port with no modem lines, such as a pseudo-terminal,
    refuses the call, because it has no board to reset."""
    dtr = struct.pack("I", termios.TIOCM_DTR)
    try:
        fcntl.ioctl(fd, termios.TIOCMBIC, dtr)
        time.sleep(RESET_PULSE_S)
        fcntl.ioctl(fd, termios.TIOCMBIS, dtr)
    except OSError as error:
        if error.errno not in (errno.ENOTTY, errno.EINVAL):
            raise


class PosixPort:
    def __init__(self, path, baud):
        self.fd = open_port(path, baud)

    def read(self):
        """Returns the bytes waiting, or b"" if none came within READ_TIMEOUT_S."""
        ready, _, _ = select.select([self.fd], [], [], READ_TIMEOUT_S)
        if not ready:
            return b""
        chunk = os.read(self.fd, 4096)
        if not chunk:
            raise RuntimeError("serial port closed")
        return chunk

    def close(self):
        os.close(self.fd)


class SerialPort:
    """The same port through pyserial, for Windows. `path` may also be a pyserial URL."""

    def __init__(self, path, baud):
        import serial

        self._error = serial.SerialException
        self.serial = serial.serial_for_url(path, baudrate=baud, timeout=READ_TIMEOUT_S)
        self.serial.dtr = False
        time.sleep(RESET_PULSE_S)
        self.serial.dtr = True
        self.serial.reset_input_buffer()

    def read(self):
        try:
            return self.serial.read(max(1, self.serial.in_waiting))
        except self._error as error:
            raise RuntimeError(f"serial port closed: {error}") from error

    def close(self):
        self.serial.close()


def capture(port, open_output, duration_s, header_timeout_s):
    """Writes the header and complete rows to the file `open_output()` returns, calling it once the
    header has arrived. Returns the row count.

    Ctrl+C ends the capture normally and keeps the rows received so far.
    """
    started = time.monotonic()
    pending = b""
    output = None
    rows = 0

    try:
        while True:
            elapsed = time.monotonic() - started
            if output is None and elapsed > header_timeout_s:
                raise RuntimeError(f"no CSV header within {header_timeout_s:g} s; check the port, baud rate and sketch")
            if output is not None and duration_s is not None and elapsed >= duration_s:
                return rows

            chunk = port.read()
            if not chunk:
                continue
            pending += chunk

            *lines, pending = pending.split(b"\n")
            for raw in lines:
                line = raw.rstrip(b"\r").decode("ascii", errors="replace")
                if output is None:
                    if line.startswith(HEADER_PREFIX):
                        output = open_output()
                        output.write(line + "\n")
                        output.flush()
                    continue
                if line.startswith(HEADER_PREFIX):
                    raise RuntimeError(f"board reset mid-capture after {rows} rows; the file holds the rows before the reset")
                output.write(line + "\n")
                output.flush()
                rows += 1
    except KeyboardInterrupt:
        return rows
    finally:
        if output is not None:
            output.close()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--port", required=True, help="serial device, e.g. /dev/ttyUSB0, /dev/ttyACM0 or COM3")
    parser.add_argument("--output", required=True, help="CSV file to write; an existing one is replaced once the header arrives")
    parser.add_argument("--baud", type=int, default=115200, choices=BAUDS)
    parser.add_argument("--duration", type=float, default=None, help="seconds to record after the header; default: until Ctrl+C")
    parser.add_argument("--header-timeout", type=float, default=10.0, help="seconds to wait for the CSV header")
    args = parser.parse_args(argv)

    target = os.path.abspath(args.output)
    os.makedirs(os.path.dirname(target), exist_ok=True)

    def open_output():
        # Opened only when the header arrives, so an existing file survives a capture that never
        # starts (#21).
        return open(target, "w", encoding="ascii", errors="replace", newline="")

    port = (PosixPort if termios else SerialPort)(args.port, args.baud)
    try:
        print(f"capturing {args.port} -> {args.output} (Ctrl+C to stop)", file=sys.stderr)
        rows = capture(port, open_output, args.duration, args.header_timeout)
    except RuntimeError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    finally:
        port.close()

    print(f"captured {rows} rows to {args.output}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
