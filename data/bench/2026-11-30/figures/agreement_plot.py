#!/usr/bin/env python3
"""Cary OD750 against the sampler, and growth over time, for column-run-1 and column-run-2.

    python3 repick.py && python3 agreement_plot.py && rsvg-convert run2-vs-cary.svg -o run2-vs-cary.png

Writes run2-vs-cary.svg. Standard library only.

Every input is in this repository: the picks from ../rig-data/picked-algae-run-2.csv, the Cary
draws from ../cary-od750.csv, and column-run-1 from ../../2026-11-05/figures/.

Pairing follows column-run-1's method: the sensor value for a draw is the mean of `ok` bursts
within 16 min of it. Attenuation A = -ln(level / clear), with the clear chosen by lamp state,
which is read from each burst's mean `vcc_mv` (the lamp shares the USB supply, so the rail sits
near 4860 mV with it on and 4700 mV with it off; see notes.md).

Excluded, per notes.md: the Cary rows marked Excluded or Flagged, the undiluted reads above
OD 0.3 where this Cary reads low, the 12-16 post-cleaning draw (different optical path), the
aborted bursts and the first burst after the 12-11 outage.
"""
import csv
import datetime as dt
import gzip
import math
import pathlib
import statistics as st

HERE = pathlib.Path(__file__).resolve().parent
RUN2 = HERE.parent
RUN1 = HERE.parents[1] / "2026-11-05" / "figures"
EST = dt.timezone(dt.timedelta(hours=-5))
CLEAR_ON, CLEAR_OFF, LAMP_MV = 864.0, 853.8, 4750
CLEAR_RUN1 = 854.1
EXCLUDE_BURSTS = {"1796312782", "1797377419"}          # aborted live
EXCLUDE_NEAR = [dt.datetime(2026, 12, 11, 4, 40, tzinfo=EST)]   # first burst after the outage
TOPUPS = [dt.datetime(2026, 11, 9, 19, 38), dt.datetime(2026, 11, 11, 21, 54),
          dt.datetime(2026, 11, 14, 0, 26)]


def burst_vcc():
    """Mean vcc_mv per burst, for the lamp state."""
    total, count = {}, {}
    for path in sorted((RUN2 / "rig-data" / "algae-run-2").glob("raw-*.csv.gz")):
        with gzip.open(path, "rt") as fh:
            for row in csv.DictReader(fh):
                if row["phase"] != "burst":
                    continue
                b = row["burst"]
                total[b] = total.get(b, 0) + int(row["vcc_mv"])
                count[b] = count.get(b, 0) + 1
    return {b: total[b] / count[b] for b in total}


def run2_bursts():
    vcc = burst_vcc()
    out = []
    for row in csv.DictReader(open(RUN2 / "rig-data" / "picked-algae-run-2.csv")):
        if row["verdict"] != "ok" or not row["sample_level"] or row["burst"] in EXCLUDE_BURSTS:
            continue
        t = dt.datetime.fromisoformat(row["time_utc"]).astimezone(EST)
        if any(abs((t - x).total_seconds()) < 120 for x in EXCLUDE_NEAR):
            continue
        out.append((t, float(row["sample_level"]), vcc.get(row["burst"], 4860) > LAMP_MV))
    return out


def run2_cary():
    draws = {dt.datetime(2026, 11, 30, 22, 35, tzinfo=EST): [0.31]}   # start anchor, notes.md
    for row in csv.DictReader(open(RUN2 / "cary-od750.csv")):
        note = row["notes"]
        if note.startswith(("Excluded", "Flagged", "After cleaning")):
            continue
        if row["dilution_sample_to_di"] == "undiluted" and float(row["od750"]) > 0.3:
            continue
        t = dt.datetime.strptime(row["drawn_local"], "%Y-%m-%d %H:%M").replace(tzinfo=EST)
        draws.setdefault(t, []).append(float(row["od750"]))
    return [(t, st.mean(v)) for t, v in sorted(draws.items())]


def pair_run2():
    bursts = run2_bursts()
    pts = []
    for t, od in run2_cary():
        near = [(c, on) for bt, c, on in bursts if abs((bt - t).total_seconds()) <= 16 * 60]
        if not near:
            continue
        lamp_on = sum(o for _, o in near) / len(near) > 0.5
        level = st.mean(c for c, _ in near)
        pts.append((t, od, -math.log(level / (CLEAR_ON if lamp_on else CLEAR_OFF))))
    return pts


def pair_run1():
    sens = [(dt.datetime.strptime(r["time_local"], "%Y-%m-%d %H:%M"), float(r["a2_counts"]))
            for r in csv.DictReader(open(RUN1 / "growth_test_sensor.csv"))]
    agree, growth = [], []
    for r in csv.DictReader(open(RUN1 / "growth_test_cary.csv")):
        t = dt.datetime.strptime(r["time_local"], "%Y-%m-%d %H:%M")
        od = float(r["mean_od750"])
        if r["note"] and r["note"] != "Cary blank shifted 0.01":
            continue
        growth.append(((t - dt.datetime(2026, 11, 8, 10, 20)).total_seconds() / 86400, od))
        near = [c for s, c in sens if abs((s - t).total_seconds()) <= 16 * 60
                and not any(min(s, t) < u < max(s, t) for u in TOPUPS)]
        if near:
            agree.append((-math.log(st.mean(near) / CLEAR_RUN1), od))
    return agree, sorted(growth)


def linfit(xs, ys):
    b = st.covariance(xs, ys) / st.variance(xs)
    return st.mean(ys) - b * st.mean(xs), b


W, H = 1600, 760
SURF, INK, INK2, GRID, C1, C2 = "#fcfcfb", "#0b0b0b", "#52514e", "#e6e5e1", "#2a78d6", "#eb6834"


def panel(svg, L, R, T, B, xr, yr, xt, yt, xl, yl, title, log=False):
    X = lambda v: L + (v - xr[0]) / (xr[1] - xr[0]) * (R - L)
    if log:
        Y = lambda v: B - (math.log(v) - math.log(yr[0])) / (math.log(yr[1]) - math.log(yr[0])) * (B - T)
    else:
        Y = lambda v: B - (v - yr[0]) / (yr[1] - yr[0]) * (B - T)
    for v in xt:
        svg.append(f'<line x1="{X(v):.1f}" x2="{X(v):.1f}" y1="{T}" y2="{B}" stroke="{GRID}"/>'
                   f'<text x="{X(v):.1f}" y="{B + 28}" font-size="18" fill="{INK2}" text-anchor="middle">{v:g}</text>')
    for v in yt:
        svg.append(f'<line x1="{L}" x2="{R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="{GRID}"/>'
                   f'<text x="{L - 10}" y="{Y(v) + 6:.1f}" font-size="18" fill="{INK2}" text-anchor="end">{v:g}</text>')
    svg.append(f'<text x="{L}" y="{T - 24}" font-size="22" font-weight="bold" fill="{INK}">{title}</text>')
    svg.append(f'<text x="{(L + R) / 2:.1f}" y="{B + 60}" font-size="19" fill="{INK}" text-anchor="middle">{xl}</text>')
    svg.append(f'<text x="{L - 62}" y="{(T + B) / 2:.1f}" font-size="19" fill="{INK}" text-anchor="middle" '
               f'transform="rotate(-90 {L - 62} {(T + B) / 2:.1f})">{yl}</text>')
    return X, Y


def main():
    r2 = pair_run2()
    r1_agree, r1_growth = pair_run1()
    a0, b0 = linfit([a for _, _, a in r2], [od for _, od, _ in r2])
    t0 = dt.datetime(2026, 11, 30, 22, 7, tzinfo=EST)
    r2_growth = sorted(((t - t0).total_seconds() / 86400, od) for t, od, _ in r2)

    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
           'font-family="Helvetica, Arial, sans-serif">', f'<rect width="{W}" height="{H}" fill="{SURF}"/>']
    X, Y = panel(svg, 120, 740, 90, 620, (0, 0.6), (0, 3.2), [0, .1, .2, .3, .4, .5, .6],
                 [0, .5, 1, 1.5, 2, 2.5, 3], "Sensor attenuation A = −ln(counts / clear)",
                 "Cary OD750", "a. Cary OD750 against the sampler")
    curve = " ".join(f"{X(v):.1f},{Y(3.99 * v ** 0.63):.1f}" for v in (0.005 + i * 0.0045 for i in range(101)))
    svg.append(f'<polyline points="{curve}" fill="none" stroke="{C1}" stroke-width="2" stroke-dasharray="8 6"/>')
    svg.append(f'<line x1="{X(0):.1f}" y1="{Y(a0):.1f}" x2="{X(0.56):.1f}" y2="{Y(a0 + b0 * 0.56):.1f}" '
               f'stroke="{C2}" stroke-width="2"/>')
    for a, od in r1_agree:
        svg.append(f'<circle cx="{X(a):.1f}" cy="{Y(od):.1f}" r="7" fill="{C1}" stroke="{SURF}" stroke-width="2"/>')
    for _, od, a in r2:
        svg.append(f'<rect x="{X(a) - 6:.1f}" y="{Y(od) - 6:.1f}" width="12" height="12" fill="{C2}" '
                   f'stroke="{SURF}" stroke-width="2"/>')
    svg.append(f'<text x="{X(0.02):.1f}" y="{Y(3.0):.1f}" font-size="17" fill="{INK}">'
               f'Run 2: OD = {a0:.2f} + {b0:.2f} A (solid)</text>')
    svg.append(f'<text x="{X(0.02):.1f}" y="{Y(2.8):.1f}" font-size="17" fill="{INK}">'
               'Run 1: OD = 3.99 A^0.63 (dashed)</text>')

    X, Y = panel(svg, 900, 1540, 90, 620, (0, 13), (0.2, 4), list(range(0, 14, 2)), [0.2, 0.5, 1, 2, 4],
                 "Days from start", "Cary OD750 (log scale)", "b. Growth, Cary OD750", log=True)
    for series, colour, marker in ((r1_growth, C1, "c"), (r2_growth, C2, "s")):
        svg.append(f'<polyline points="{" ".join(f"{X(d):.1f},{Y(o):.1f}" for d, o in series)}" '
                   f'fill="none" stroke="{colour}" stroke-width="2"/>')
        for d, o in series:
            svg.append(f'<circle cx="{X(d):.1f}" cy="{Y(o):.1f}" r="7" fill="{colour}" stroke="{SURF}" stroke-width="2"/>'
                       if marker == "c" else
                       f'<rect x="{X(d) - 6:.1f}" y="{Y(o) - 6:.1f}" width="12" height="12" fill="{colour}" '
                       f'stroke="{SURF}" stroke-width="2"/>')
    ly = H - 22
    svg.append(f'<circle cx="128" cy="{ly - 6}" r="7" fill="{C1}"/><text x="144" y="{ly}" font-size="18" '
               f'fill="{INK}">Column-run-1 (growth test from 11-08 10:20, after a 1 L BG-11 top-up)</text>')
    svg.append(f'<rect x="800" y="{ly - 12}" width="12" height="12" fill="{C2}"/><text x="820" y="{ly}" '
               f'font-size="18" fill="{INK}">Column-run-2 (from inoculation 11-30 22:07)</text>')
    svg.append("</svg>")
    (HERE / "run2-vs-cary.svg").write_text("\n".join(svg))
    print(f"column-run-1: {len(r1_agree)} paired draws; column-run-2: {len(r2)}")
    print(f"column-run-2 fit: OD = {a0:+.3f} + {b0:.3f} A")


if __name__ == "__main__":
    main()
