#!/usr/bin/env python3
"""Pick culture readings from a plain stream of Nano rows: one CSV row per burst, on stdout.

For a sampler whose motor runs on its own timer, with no link to the logger, such as a log from
tools/capture_serial.py. Nothing marks where a burst starts, so bursts are found in the signal:
between bursts the beam reads one steady level, and during one it swings between culture and air.
Rows that move by at least motion_step from the row before, within gap_s of each other, form one
burst, which is then picked as rig.py picks it. A burst with fewer than min_moving_rows moving rows
is a bubble or a bump, not a burst, and so is one that swings less than min_swing. A crank that
does not turn makes no burst at all, so a stall shows as a gap in the cadence, not as a no_motion
verdict. The levels and channel come from rig.toml; an optional [detect] table overrides DETECT.
Modifies no files.

    pick_stream.py capture.csv
"""
import argparse
import csv
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import rig  # noqa: E402

DETECT = {"motion_step": 10.0, "gap_s": 5.0, "min_moving_rows": 10}


def rows(paths, column):
    """Yield (seconds, counts) from each file in turn, from its timestamp_ms column.

    A Nano that resets restarts its clock, so a step back in time starts a new segment, offset to
    follow the last row before it."""
    offset = 0.0
    last = None
    for path in paths:
        with open(path, encoding="ascii", errors="replace") as source:
            for row in csv.DictReader(source):
                try:
                    t = float(row["timestamp_ms"]) / 1000.0
                    value = float(row[column])
                except (KeyError, TypeError, ValueError):
                    continue
                if last is not None and t + offset < last:
                    offset = last - t
                last = t + offset
                yield last, value


def find_bursts(samples, detect, min_swing):
    """Return the bursts as lists of (seconds, counts), from the first moving row's predecessor to
    the last moving row."""
    bursts = []
    current = []  # the burst so far, up to its last moving row
    still = []  # still rows since then: kept if the burst moves again within gap_s
    last_move = None
    previous = None
    for t, value in samples:
        if previous is not None and abs(value - previous[1]) >= detect["motion_step"]:
            if current and t - last_move > detect["gap_s"]:
                bursts.append(current)
                current, still = [], []
            if not current:
                current = [previous]
            current += still + [(t, value)]
            still = []
            last_move = t
        elif current:
            if t - last_move > detect["gap_s"]:
                bursts.append(current)
                current, still = [], []
            else:
                still.append((t, value))
        previous = (t, value)
    if current:
        bursts.append(current)
    return [b for b in bursts if moving_rows(b, detect) >= detect["min_moving_rows"] and swing(b) >= min_swing]


def swing(burst):
    values = [v for _, v in burst]
    return max(values) - min(values)


def moving_rows(burst, detect):
    return sum(1 for a, b in zip(burst, burst[1:]) if abs(b[1] - a[1]) >= detect["motion_step"])


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("raw", nargs="+")
    parser.add_argument("--config", default=str(pathlib.Path(__file__).with_name("rig.toml")))
    args = parser.parse_args()
    config = rig.load_config(args.config)
    detect = {**DETECT, **config.get("detect", {})}
    column = f"adc_counts_{config['channel']}"
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["start_s", "end_s", "burst_rows", "sample_level", "sample_rows", "sample_std", "air_level", "verdict"])
    for burst in find_bursts(rows(args.raw, column), detect, config["levels"]["min_swing"]):
        values = [v for _, v in burst]
        out.writerow([f"{burst[0][0]:.2f}", f"{burst[-1][0]:.2f}", len(values), *rig.pick_sample(values, config["levels"])])
    return 0


if __name__ == "__main__":
    sys.exit(main())
