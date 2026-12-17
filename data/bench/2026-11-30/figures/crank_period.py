#!/usr/bin/env python3
"""Crank period of column-run-2, from the air-to-liquid crossings inside each burst.

    python3 crank_period.py [YYYYMMDD ...]

With no arguments it reports every day of the run. Standard library only.

Each stroke pulls liquid past the beam and then releases it, so a2 alternates between an air
plateau and a liquid plateau. Rows are labelled air below 460 counts and liquid above 480, with
the band between left unlabelled so a crossing is not split by noise; runs shorter than 15 rows
(0.3 s) are dropped, and the period is the median spacing between successive liquid starts.

This is the measurement behind the throttle ladder in notes.md: the crank slowed from 2.8 s per
turn at the start to about 6 s by 12-08, and each throttle rise restored roughly 4-4.5 s.
"""
import collections
import csv
import gzip
import pathlib
import statistics as st
import sys

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE.parent / "rig-data" / "algae-run-2"
AIR, LIQUID, MIN_RUN, ROW_S = 460.0, 480.0, 15, 0.02


def runs(labels):
    out = []
    for x in labels:
        if out and out[-1][0] == x:
            out[-1][1] += 1
        else:
            out.append([x, 1])
    return out


def burst_period(values):
    labels = []
    cur = None
    for v in values:
        if v < AIR:
            cur = "A"
        elif v > LIQUID:
            cur = "L"
        labels.append(cur)
    clean = []
    for sym, n in [r for r in runs(labels) if r[0]]:
        if n < MIN_RUN:
            continue
        if clean and clean[-1][0] == sym:
            clean[-1][1] += n
        else:
            clean.append([sym, n])
    pos, starts = 0, []
    for sym, n in clean:
        if sym == "L":
            starts.append(pos)
        pos += n
    gaps = [(b - a) * ROW_S for a, b in zip(starts, starts[1:])]
    return st.median(gaps) if len(gaps) >= 2 else None


def main(days):
    files = [DATA / f"raw-{d}.csv.gz" for d in days] if days else sorted(DATA.glob("raw-*.csv.gz"))
    print("day        bursts  median period  range")
    for path in files:
        bursts = collections.defaultdict(list)
        with gzip.open(path, "rt") as fh:
            for row in csv.DictReader(fh):
                if row["phase"] == "burst":
                    bursts[row["burst"]].append(float(row["adc_counts_a2"]))
        periods = [p for p in (burst_period(v) for v in bursts.values()) if p]
        if periods:
            print(f"{path.stem[4:12]}  {len(periods):6d}  {st.median(periods):11.2f} s  "
                  f"{min(periods):.2f}-{max(periods):.2f} s")


if __name__ == "__main__":
    main(sys.argv[1:])
