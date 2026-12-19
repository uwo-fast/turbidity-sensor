#!/usr/bin/env python3
"""Reassembly repeatability: the spread in the clear across five rebuilds of the optical chain.

    python3 reassembly.py

Standard library only, reading only from this repository.

Five complete rebuilds of the fluid and optical chain, the same blank liquid throughout, nothing
cleaned between rounds. Rounds are split on the `start` and `stop` events rather than by eye.
Bursts with a plateau sd of 8 counts or more are dropped as bad draws; the spread is insensitive
to that threshold (see the robustness lines it prints). The first burst of round 1 is dropped as
the line was still settling.

The question it answers: cleaning the line means taking the FEP tube out of the case and refitting
it, and the tube is the cuvette. If the clear repeats tightly, a calibration survives cleaning.
"""
import collections
import csv
import datetime as dt
import gzip
import math
import pathlib
import statistics as st

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE.parent / "rig-data" / "algae-run-2-reassembly"
BENCH_K, BENCH_P = 5.751, 0.715     # bench curve, OD = K * A**P


def rounds():
    events = [(dt.datetime.fromisoformat(r["time_utc"]), r["event"])
              for r in csv.DictReader(open(DATA / "events.csv"))]
    spans, start = [], None
    for t, event in events:
        if event == "start":
            start = t
        elif event == "stop" and start:
            spans.append((start, t))
            start = None
    return spans


def vcc_by_burst():
    out = collections.defaultdict(list)
    for path in sorted(DATA.glob("raw-*.csv.gz")):
        with gzip.open(path, "rt") as fh:
            for row in csv.DictReader(fh):
                if row["phase"] == "burst":
                    out[row["burst"]].append(int(row["vcc_mv"]))
    return {b: st.median(v) for b, v in out.items()}


def medians(sd_limit):
    rows = list(csv.DictReader(open(DATA / "summary.csv")))
    out = []
    for i, (a, b) in enumerate(rounds(), 1):
        use = [r for r in rows
               if a <= dt.datetime.fromisoformat(r["time_utc"]) <= b
               and r["verdict"] == "ok" and r["sample_level"]
               and float(r["sample_std"]) < sd_limit]
        if i == 1:
            use = use[1:]
        out.append((i, use))
    return out


def main():
    vcc = vcc_by_burst()
    print("round  bursts  clear    within-round sd   air     vcc")
    levels = []
    for i, use in medians(8.0):
        lv = [float(r["sample_level"]) for r in use]
        air = [float(r["air_level"]) for r in use if r["air_level"]]
        levels.append(st.median(lv))
        print(f"{i:5d}  {len(use):6d}  {st.median(lv):7.2f}  {st.stdev(lv):15.2f}  {st.median(air):5.1f}  "
              f"{st.median([vcc[r['burst']] for r in use]):.0f}")

    sd, mean = st.stdev(levels), st.mean(levels)
    noise = st.mean([st.stdev([float(r["sample_level"]) for r in u]) for _, u in medians(8.0)])
    print(f"\n{len(levels)} rebuilds: mean {mean:.1f}, sd {sd:.2f} counts ({100 * sd / mean:.2f} %), "
          f"range {max(levels) - min(levels):.1f} ({100 * (max(levels) - min(levels)) / mean:.2f} %)")
    print(f"within a round the sensor repeats to {noise:.2f} counts, so the rebuild scatter is "
          f"{sd / noise:.0f}x the measurement noise")

    print("\nrobustness to the bad-draw threshold:")
    for limit in (1e9, 8.0, 3.0):
        lv = [st.median([float(r["sample_level"]) for r in u]) for _, u in medians(limit)]
        label = "every ok burst" if limit > 1e8 else f"plateau sd < {limit:g}"
        print(f"   {label:18s} sd {st.stdev(lv):.2f} counts ({100 * st.stdev(lv) / st.mean(lv):.2f} %)")

    print("\nwhat one sd of rebuild costs, if the clear is not remeasured:")
    for od in (0.3, 1.0, 2.0, 3.0):
        a = (od / BENCH_K) ** (1 / BENCH_P)
        print(f"   OD {od:.1f}: {100 * ((BENCH_K * (a + sd / mean) ** BENCH_P) / od - 1):+5.1f} %")


if __name__ == "__main__":
    main()
