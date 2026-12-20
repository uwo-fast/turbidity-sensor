"""Figures beyond the Validation set: one sampling stroke, a normal and a stalled burst, the December bench series, the
reassembly spread and the syringe forces.

    .venv/bin/python extras.py

stroke: the cleanest burst of column-run-2 by a fixed score (stroke_candidates), whole and one stroke of it, with the
rows the rig's picker keeps. burst_stall: column-run-1's normal burst on 11-10 09:04 beside the first stalled one,
11-15 08:34. december: the 12-16/17 bench series' power law, its residuals, and the supply step against density from
its lamp flips. reassembly: the clear reading through five rebuilds. syringe: breakaway and glide force by syringe.
"""
import csv
import gzip
import importlib.util
import statistics as st

import numpy as np

import data as D
import style
from style import plt

spec = importlib.util.spec_from_file_location("rig", D.ROOT / "rig" / "pi" / "rig.py")
rig = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rig)

ROW_S = 0.02
RUN2_LEVELS = {"air_reference": 420.0, "near_air": 50.0, "plateau_rows": 5, "plateau_step": 3.0,
               "min_sample_rows": 25, "min_swing": 100.0}  # figures/pick-analysis.toml, the run's analysis picks
RUN1_LEVELS = dict(RUN2_LEVELS, air_reference=466.0, near_air=60.0)  # rig/pi/rig.toml, column-run-1's air near 470


def burst_values(folder, burst_id):
    out = []
    for path in sorted((D.BENCH / folder).glob("raw-*.csv.gz")):
        with gzip.open(path, "rt", newline="") as fh:
            for r in csv.DictReader(fh):
                if r["phase"] == "burst" and r["burst"] == burst_id:
                    out.append(float(r["adc_counts_a2"]))
        if out:
            return out
    raise SystemExit(f"burst {burst_id} not found in {folder}")


def plateau_spans(values, levels):
    """(start, end) of each steady stretch, by the same rule as rig.plateaus, checked against it."""
    spans, start = [], 0
    for i in range(1, len(values) + 1):
        if i == len(values) or abs(values[i] - values[i - 1]) >= levels["plateau_step"]:
            if i - start >= levels["plateau_rows"]:
                spans.append((start, i))
            start = i
    assert [values[a:b] for a, b in spans] == rig.plateaus(values, levels["plateau_rows"], levels["plateau_step"])
    return spans


def classify(values, levels):
    """Culture and air plateaus, as pick_sample sorts them, and its reading and verdict."""
    top = levels["air_reference"] + levels["near_air"]
    bottom = levels["air_reference"] - levels["near_air"]
    spans = plateau_spans(values, levels)
    culture = [(a, b) for a, b in spans if st.median(values[a:b]) > top]
    air = [(a, b) for a, b in spans if bottom <= st.median(values[a:b]) <= top]
    sample, _, _, air_level, verdict = rig.pick_sample(values, levels)
    return culture, air, sample, air_level, verdict


def stroke_candidates():
    """Score every column-run-2 burst for a clean waveform: split each burst at the midpoint between its 10th and 90th
    percentile, count stretches of at least 15 rows, and reward regular stroke periods and rows near the two levels."""
    acc = {}
    for path in sorted((D.BENCH / "2026-11-30/rig-data/algae-run-2").glob("raw-*.csv.gz")):
        with gzip.open(path, "rt", newline="") as fh:
            for r in csv.DictReader(fh):
                if r["phase"] == "burst":
                    acc.setdefault(r["burst"], []).append(float(r["adc_counts_a2"]))
    scored = []
    for bid, v in acc.items():
        s = sorted(v)
        air, liq = s[len(v) // 10], s[9 * len(v) // 10]
        if len(v) < 900 or liq - air < 200:
            continue
        mid, half = (air + liq) / 2, 0.25 * (liq - air)
        labels = ["L" if x > mid + half else "A" if x < mid - half else None for x in v]
        runs = []
        for x in labels:
            if runs and runs[-1][0] == x:
                runs[-1][1] += 1
            else:
                runs.append([x, 1])
        merged = []
        for x, n in (r for r in runs if r[0] and r[1] >= 15):
            if merged and merged[-1][0] == x:
                merged[-1][1] += n
            else:
                merged.append([x, n])
        starts, pos = [], 0
        for x, n in merged:
            if x == "L":
                starts.append(pos)
            pos += n
        gaps = [b - a for a, b in zip(starts, starts[1:])]
        if len(gaps) < 3:
            continue
        cv = st.pstdev(gaps) / st.mean(gaps)
        near = sum(abs(x - liq) < 15 or abs(x - air) < 15 for x in v) / len(v)
        scored.append((near * (1 - cv), bid))
    return sorted(scored, reverse=True)


KEPT = style.AQUA  # rows the picker keeps as culture: not a run colour


def stroke():
    bid = "1796543182"  # 12-06 02:46, one of the four best by stroke_candidates and the most regular by eye
    v = burst_values("2026-11-30/rig-data/algae-run-2", bid)
    culture, air, sample, air_level, verdict = classify(v, RUN2_LEVELS)
    t = np.arange(len(v)) * ROW_S
    band = (RUN2_LEVELS["air_reference"] - RUN2_LEVELS["near_air"], RUN2_LEVELS["air_reference"] + RUN2_LEVELS["near_air"])
    fig, (a, b) = plt.subplots(2, 1, figsize=(7.2, 5.4), gridspec_kw={"hspace": 0.45, "height_ratios": [1, 1.15]})
    fig.subplots_adjust(top=0.86)
    for ax in (a, b):
        ax.axhspan(*band, color="#f2f2f2", linewidth=0, zorder=0)
        ax.axhline(D.CLEAR[2], color=style.INK2, linewidth=0.8, linestyle=(0, (4, 3)))
        ax.plot(t, v, color=style.INK2, linewidth=0.7, zorder=2)
        for s0, s1 in culture:
            ax.plot(t[s0:s1], v[s0:s1], color=KEPT, linewidth=1.8, zorder=3)
        for s0, s1 in air:
            ax.plot(t[s0:s1], v[s0:s1], color=style.INK, linewidth=1.8, zorder=3)
        ax.axhline(sample, color=KEPT, linewidth=0.8, linestyle=(0, (1, 2)))
        ax.set_ylabel("Reading (counts)")
        ax.set_ylim(0, 900)
    a.set_xlabel("Time in the burst (s)")
    style.panel(a, "a")

    # one stroke: consecutive stretches of one kind form a phase; the first culture phase between two air phases is the
    # stroke, and the zones between the phases are the draw and the return
    phases = []
    for kind, (s0, s1) in sorted([("air", x) for x in air] + [("culture", x) for x in culture], key=lambda z: z[1][0]):
        if phases and phases[-1][0] == kind:
            phases[-1][2] = s1
        else:
            phases.append([kind, s0, s1])
    i = next(j for j in range(1, len(phases) - 1)
             if phases[j][0] == "culture" and phases[j - 1][0] == "air" and phases[j + 1][0] == "air")
    a0, a1 = phases[i - 1][2], phases[i + 1][1]
    # the culture is in the beam from the first of 10 rows in a row within 15 counts of the reading to the last such row
    near = [abs(x - sample) <= 15 for x in v]
    c0 = next(j for j in range(a0, a1) if all(near[j:j + 10]))
    c1 = next(j for j in range(a1, a0, -1) if all(near[j - 10:j]))
    lo, hi = phases[i - 1][1], phases[i + 1][2]
    b.set_xlim(t[lo], t[hi - 1])
    for x in (a0, c0, c1, a1):
        b.axvline(t[x], color=style.INK2, linewidth=0.6, linestyle=(0, (2, 2)))
    for x0, x1, y, label in ((lo, a0, 490, "air in the tube"), (a0, c0, 720, "draw"),
                             (c0, c1, 700, "culture in the beam"), (c1, a1, 720, "return"),
                             (a1, hi - 1, 490, "air in the tube")):
        b.text((t[x0] + t[x1]) / 2, y, label, ha="center", va="bottom", fontsize=7, color=style.INK)
    b.set_xlabel("Time in the burst (s)")
    style.panel(b, "b")
    handles = [plt.Line2D([], [], color=KEPT, linewidth=1.8), plt.Line2D([], [], color=style.INK, linewidth=1.8),
               plt.Line2D([], [], color=style.INK2, linewidth=0.7),
               plt.Line2D([], [], color=KEPT, linewidth=0.8, linestyle=(0, (1, 2))),
               plt.Line2D([], [], color=style.INK2, linewidth=0.8, linestyle=(0, (4, 3))),
               plt.Rectangle((0, 0), 1, 1, color="#f2f2f2")]
    labels = ["Culture, kept by the picker", f"Air, level {air_level:.0f}", "Every row, 50 Hz",
              f"Reading: median of the kept rows, {sample:.0f}", f"Clear water through this line, {D.CLEAR[2]:.0f}",
              f"Picker's air window, {band[0]:.0f}-{band[1]:.0f}"]
    fig.legend(handles, labels, loc="upper center", ncol=3, fontsize=7, bbox_to_anchor=(0.5, 1.0))
    return style.save(fig, "stroke")


def burst_stall():
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.0), sharey=True, gridspec_kw={"wspace": 0.08})
    for ax, letter, bid in zip(axes, "ab", ("1794319441", "1794749641")):
        v = burst_values("2026-11-05/rig-data/algae-run-1c", bid)
        culture, _, _, _, verdict = classify(v, RUN1_LEVELS)
        t = np.arange(len(v)) * ROW_S
        ax.plot(t, v, color=style.INK2, linewidth=0.7)
        for s0, s1 in culture if verdict in ("ok", "thin") else ():  # no_motion: no reading is used
            ax.plot(t[s0:s1], v[s0:s1], color=KEPT, linewidth=1.8)
        ax.text(0.98, 0.97, f"verdict {verdict}; swing {max(v) - min(v):.0f} counts", transform=ax.transAxes,
                ha="right", va="top", fontsize=7, color=style.INK,
                bbox=dict(facecolor="white", edgecolor="none", pad=1.5))
        ax.set_xlabel("Time in the burst (s)")
        ax.set_ylim(0, 1000)
        style.panel(ax, letter)
    axes[0].set_ylabel("Reading (counts)")
    axes[1].plot([], [], color=KEPT, linewidth=1.8, label="Culture, kept by the picker")
    axes[1].plot([], [], color=style.INK2, linewidth=0.7, label="Every row, 50 Hz")
    axes[1].legend(loc="center right", fontsize=7)
    return style.save(fig, "burst_stall")


def december():
    clear, pts = D.december_series()
    A = np.array([D.attenuation(p[2], clear["on"]) for p in pts])
    od = np.array([p[1] for p in pts])
    k, p = D.december_curve("on")
    fig, (a, b, c) = plt.subplots(1, 3, figsize=(7.2, 2.7), gridspec_kw={"wspace": 0.5})
    kw = dict(s=20, marker="D", color=style.AQUA, zorder=3)
    x = np.linspace(A.min() * 0.8, A.max() * 1.05, 100)
    a.plot(x, k * x ** p, color=style.INK2, linewidth=1.2, label=f"OD = {k:.2f} A$^{{{p:.2f}}}$")
    a.scatter(A, od, **kw)
    a.set_xlabel("Attenuation A = −ln(reading / clear)")
    a.set_ylabel("Cary OD750")
    a.legend(loc="upper left", fontsize=7)
    b.axhline(0, color=style.INK2, linewidth=0.6)
    b.scatter(od, 100 * (k * A ** p / od - 1), **kw)
    b.set_xlabel("Cary OD750")
    b.set_ylabel(style.ERR_LABEL)
    f = D.bench_flips()
    c.scatter([a_ for a_, _ in f], [r for _, r in f], **kw)
    c.set_xlabel("Attenuation A")
    c.set_ylabel("Step (counts/mV)")
    c.set_ylim(0, None)
    for ax, letter in zip((a, b, c), "abc"):
        style.panel(ax, letter)
    return style.save(fig, "december")


def reassembly():
    d = D.BENCH / "2026-11-30/rig-data/algae-run-2-reassembly"
    spans, start = [], None
    for r in D.rows(d / "events.csv"):
        t = D.local(r["time_utc"])
        if r["event"] == "start":
            start = t
        elif r["event"] == "stop" and start:
            spans.append((start, t))
            start = None
    rs = [r for r in D.rows(d / "summary.csv") if r["verdict"] == "ok" and r["sample_level"]]
    fig, ax = plt.subplots(figsize=(4.2, 3.0))
    medians = []
    for i, (a, b) in enumerate(spans, 1):
        use = [r for r in rs if a <= D.local(r["time_utc"]) <= b and float(r["sample_std"]) < 8]
        if i == 1:
            use = use[1:]  # the line was still settling in round 1's first burst (figures/reassembly.py)
        lv = [float(r["sample_level"]) for r in use]
        medians.append(st.median(lv))
        ax.scatter([i] * len(lv), lv, s=10, color=style.GREY, zorder=3, label="One burst" if i == 1 else None)
        ax.plot([i - 0.2, i + 0.2], [medians[-1]] * 2, color=style.INK, linewidth=2, zorder=4,
                label="Median of the rebuild" if i == 1 else None)
    m, sd = st.mean(medians), st.stdev(medians)
    ax.axhspan(m - sd, m + sd, color="#f2f2f2", linewidth=0, zorder=0, label="Mean ± 1 sd of the medians")
    ax.axhline(m, color=style.INK2, linewidth=0.8)
    ax.set_xticks(range(1, len(spans) + 1))
    ax.set_xlabel("Rebuild")
    ax.set_ylabel("Clear reading, DI (counts)")
    ax.legend(loc="upper right", fontsize=7)
    return style.save(fig, "reassembly")


def syringe():
    rs = D.rows(D.BENCH / "2026-11-30/syringe-forces-2026-12-19.csv")
    groups = [("New A", lambda r: r["unit"] == "new-a"), ("New B", lambda r: r["unit"] == "new-b"),
              ("Column-run-1 used", lambda r: r["unit"] == "column-run-1" and r["condition"] == "as used"),
              ("Column-run-1 wiped", lambda r: r["unit"] == "column-run-1" and r["condition"] == "cleaned"),
              ("Bench refit used", lambda r: r["unit"] == "bench-refit" and r["condition"] == "as used"),
              ("Bench refit wiped", lambda r: r["unit"] == "bench-refit" and r["condition"] == "cleaned"),
              ("Column-run-2 used", lambda r: r["unit"] == "column-run-2" and r["condition"] == "as used"),
              ("Column-run-2 wiped", lambda r: r["unit"] == "column-run-2" and r["condition"] == "cleaned")]
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.2, 3.2), sharey=True, gridspec_kw={"wspace": 0.08})
    for i, (name, f) in enumerate(groups):
        g = [r for r in rs if f(r)]
        assert len(g) == 5, name
        static = [float(r["static_g"]) for r in g]
        glide = [(float(r["dynamic_lower_g"]) + float(r["dynamic_upper_g"])) / 2 for r in g]
        for ax, vals in ((a, static), (b, glide)):
            ax.scatter([i] * len(vals), vals, s=10, color=style.GREY, zorder=3)
            ax.plot([i - 0.25, i + 0.25], [st.median(vals)] * 2, color=style.INK, linewidth=2, zorder=4)
    from matplotlib.ticker import FixedLocator, NullFormatter, ScalarFormatter
    for ax, letter in ((a, "a"), (b, "b")):
        ax.set_yscale("log")
        ax.yaxis.set_major_locator(FixedLocator([100, 200, 300, 500, 1000, 2000]))
        ax.yaxis.set_major_formatter(ScalarFormatter())
        ax.yaxis.set_minor_formatter(NullFormatter())
        ax.set_xticks(range(len(groups)))
        ax.set_xticklabels([n for n, _ in groups], fontsize=7, rotation=40, ha="right", rotation_mode="anchor")
        style.panel(ax, letter)
    a.set_ylabel("Force (gf, log scale)")
    a.text(0.02, 0.97, "breakaway", transform=a.transAxes, va="top", fontsize=8)
    b.text(0.02, 0.97, "glide, midpoint of the range held", transform=b.transAxes, va="top", fontsize=8)
    b.scatter([], [], s=10, color=style.GREY, label="One press")
    b.plot([], [], color=style.INK, linewidth=2, label="Median of five")
    b.legend(loc="lower right", fontsize=7)
    return style.save(fig, "syringe")


if __name__ == "__main__":
    print("cleanest column-run-2 bursts:", [(round(s, 3), b) for s, b in stroke_candidates()[:4]])
    for fn in (stroke, burst_stall, december, reassembly, syringe):
        print(fn())
