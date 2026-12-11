#!/usr/bin/env python3
"""Tests for rig/pi/pick_stream.py: finding bursts in a stream with no burst marks."""
import csv
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
RIG_DIR = ROOT / "rig" / "pi"
CAPTURES = ROOT / "data" / "bench" / "2026-11-05"
sys.path.insert(0, str(RIG_DIR))

import pick_stream  # noqa: E402

LEVELS = {"air_reference": 474.5, "near_air": 60.0, "plateau_rows": 5, "plateau_step": 3.0,
          "min_sample_rows": 25, "min_swing": 100.0}
RUNS = ("63_di_m4_t060", "65_di_m4_t080", "71_di_m4_t065_30s", "73_di_m4_t070_30s")
COLUMNS = ["timestamp_ms", "vcc_mv", "adc_counts_a0", "adc_counts_a1", "adc_counts_a2", "adc_counts_a3"]


def capture(name):
    with open(CAPTURES / f"{name}.csv", encoding="ascii") as source:
        return list(csv.DictReader(source))


def still(level, seconds, start_ms):
    """Rows at 50 Hz holding one level, with 0.5 counts of alternating noise."""
    return [{**{c: "0" for c in COLUMNS}, "timestamp_ms": str(start_ms + 20 * i),
             "adc_counts_a2": f"{level + (0.5 if i % 2 else -0.5):.2f}"} for i in range(int(seconds * 50))]


def stream(names, idle_s=60.0):
    """The captures in turn, a minute of still rows after each, on the Nano clock of each capture.

    Every capture starts its clock again, as a reset Nano does."""
    rows = []
    for name in names:
        run = capture(name)
        rows += run
        rows += still(float(run[-1]["adc_counts_a2"]), idle_s, int(run[-1]["timestamp_ms"]) + 20)
    return rows


def write(path, rows):
    with open(path, "w", encoding="ascii", newline="") as out:
        writer = csv.DictWriter(out, COLUMNS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


class FindBurstsTest(unittest.TestCase):
    def bursts(self, rows):
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / "stream.csv"
            write(path, rows)
            return pick_stream.find_bursts(pick_stream.rows([path], "adc_counts_a2"), pick_stream.DETECT,
                                           LEVELS["min_swing"])

    def test_finds_each_motor_run_and_reads_the_water(self):
        found = self.bursts(stream(RUNS))
        self.assertEqual(len(found), len(RUNS))
        for name, burst in zip(RUNS, found):
            with self.subTest(name):
                sample, _, _, _, verdict = pick_stream.rig.pick_sample([v for _, v in burst], LEVELS)
                self.assertEqual(verdict, "ok")
                self.assertAlmostEqual(sample, 851.0, delta=2.0)

    def test_a_burst_spans_its_run(self):
        run = capture("73_di_m4_t070_30s")
        moving = [i for i, row in enumerate(run) if row["state"] == "run"]
        (burst,) = self.bursts(stream(["73_di_m4_t070_30s"]))
        self.assertLessEqual(len(burst), len(moving) + 150)
        self.assertGreaterEqual(len(burst), len(moving) - 5 * 50)

    def test_the_clock_never_runs_back_across_a_reset(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / "stream.csv"
            write(path, stream(RUNS[:2]))
            times = [t for t, _ in pick_stream.rows([path], "adc_counts_a2")]
        self.assertTrue(all(b >= a for a, b in zip(times, times[1:])))

    def test_a_stalled_crank_makes_no_burst(self):
        self.assertEqual(self.bursts(stream(["69_di_m4_t050_watched"])), [])

    def test_a_single_spike_in_a_still_stream_is_not_a_burst(self):
        rows = still(851.0, 30.0, 20)
        rows[700]["adc_counts_a2"] = "147.00"  # a bubble past the beam, as on 2026-11-05
        self.assertEqual(self.bursts(rows), [])


    def test_noise_that_never_swings_far_is_not_a_burst(self):
        rows = still(851.0, 30.0, 20)
        for i in range(500, 560):
            rows[i]["adc_counts_a2"] = f"{851.0 + (12.0 if i % 2 else -12.0):.2f}"  # moving rows, a 24-count swing
        self.assertEqual(self.bursts(rows), [])


class CommandTest(unittest.TestCase):
    def test_prints_one_row_per_burst(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / "stream.csv"
            write(path, stream(RUNS))
            out = subprocess.run([sys.executable, str(RIG_DIR / "pick_stream.py"), str(path)],
                                 capture_output=True, text=True, check=True).stdout
        rows = list(csv.DictReader(out.splitlines()))
        self.assertEqual(len(rows), len(RUNS))
        self.assertTrue(all(row["verdict"] == "ok" for row in rows), rows)


if __name__ == "__main__":
    unittest.main()
