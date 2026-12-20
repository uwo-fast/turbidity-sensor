"""Accuracy when calibrated in place, and test 3 (README): the October curve across growth phase, and an error budget.

Accuracy: each run's power law fitted on its own caveat-free draws, each draw predicted with itself left out, by OD.
Ratio = a draw's attenuation (published basis) over the attenuation the October curve gives at its Cary OD.
1 means the draw sits on the curve. Age is days since column-run-2's inoculation, or since column-run-1's growth test
began (11-08 10:20, three days after its inoculation).

The budget converts each source to a relative error in OD through OD = k * A**p: dOD/OD = p * dA/A, with
dA = dL/L for an error dL in a culture reading L and dA = dC/C for an error dC in the clear reading C.

    .venv/bin/python calibration.py
"""
import math
import statistics as st

import numpy as np

import data as D
import style
from style import plt

RUN_START = {1: D.RUN1_START, 2: D.RUN2_START}


def ratio(d, curve):
    k, p = curve
    return d.A / (d.od / k) ** (1 / p)


def burst_scatter(run):
    """Burst-to-burst scatter: sd of the difference between consecutive ok bursts at a steady supply, over sqrt 2."""
    bs = sorted((b for b in (D.run1_bursts() if run == 1 else D.run2_bursts()) if b.verdict == "ok"), key=lambda b: b.t)
    diff = [b1.level - b0.level for b0, b1 in zip(bs, bs[1:])
            if (b1.t - b0.t).total_seconds() < 20 * 60 and abs(b1.vcc - b0.vcc) < 30]
    return st.stdev(diff) / math.sqrt(2)


def cary_spread(draws):
    """Relative spread of the replicate reads behind each Cary value, median over draws (sd / mean)."""
    return st.median(st.stdev(d.reads) / st.mean(d.reads) for d in draws if len(d.reads) > 1)


BANDS = (("below 0.6", 0, 0.6), ("0.6-1", 0.6, 1), ("1-2", 1, 2), ("2 and above", 2, 99))


def loo(draws):
    out = []
    for i, d in enumerate(draws):
        rest = draws[:i] + draws[i + 1:]
        k, p = D.fit_power([r.A for r in rest], [r.od for r in rest])
        out.append((d, k * d.A ** p / d.od - 1))
    return out


def main():
    curve = D.october_curve()
    k, p = curve
    draws = {r: D.clean(D.run1_draws() if r == 1 else D.run2_draws()) for r in (1, 2)}

    print("accuracy calibrated in place: own power law, leave-one-out error by Cary OD")
    for r, ds in draws.items():
        e = loo(ds)
        kk, pp = D.fit_power([d.A for d in ds], [d.od for d in ds])
        print(f"column-run-{r} (n {len(ds)}, OD = {kk:.3f} A^{pp:.3f}, clear {D.CLEAR[r]}): "
              f"all median {100 * st.median(abs(x) for _, x in e):.1f} %, worst {100 * max((x for _, x in e), key=abs):+.0f} %")
        for name, lo, hi in BANDS:
            v = [x for d, x in e if lo <= d.od < hi]
            if v:
                print(f"  OD {name:12s} n {len(v):2d}, median {100 * st.median(abs(x) for x in v):4.1f} %, "
                      f"worst {100 * max(v, key=abs):+4.0f} %")
    print()

    print("ratio of attenuation to the October curve's, by draw:")
    for r, ds in draws.items():
        rs = [(d, ratio(d, curve)) for d in ds]
        print(f"column-run-{r}: " + ", ".join(f"day {(d.t - RUN_START[r]).total_seconds() / 86400:.1f} "
                                             f"OD {d.od:.2f} {x:.2f}" for d, x in rs))
        third = len(rs) // 3
        parts = [rs[:third], rs[third:2 * third], rs[2 * third:]]
        print("  median ratio by thirds of the run: " +
              ", ".join(f"{st.median(x for _, x in part):.2f} (OD {part[0][0].od:.2f}-{part[-1][0].od:.2f})" for part in parts))

    print("\nerror budget, as relative error in OD (one sd):")
    sources = {}
    for r in (1, 2):
        sb = burst_scatter(r)
        n = st.median(d.n for d in draws[r])
        sources[f"reading noise, column-run-{r} ({sb:.2f} counts a burst, {n:.0f} bursts a draw)"] = ("L", sb / math.sqrt(n))
    sources["clear reference, setup scatter (column-run-2: sd 2.4 over 41 bursts)"] = ("C", 2.4 / math.sqrt(41))
    sources["clear reference, rebuild (RA1 sd 4.9; zero if re-blanked after cleaning)"] = ("C", 4.9)
    sources["clear read lamp off, culture lamp on (bench flips: 0.02 counts/mV x 150 mV)"] = ("C", 3.0)
    sources["a draw in the other lamp state (bench flips: ~0.06 counts/mV x 150 mV; not in the total)"] = ("L", 9.0)
    print(f"  {'source':78s} " + "  ".join(f"OD {od:3.1f}" for od in (0.3, 1.0, 2.0)))
    tot = {od: [] for od in (0.3, 1.0, 2.0)}
    for name, (kind, counts) in sources.items():
        cells = []
        for od in (0.3, 1.0, 2.0):
            A = (od / k) ** (1 / p)
            L = D.CLEAR[2] * math.exp(-A)
            e = p * (counts / L if kind == "L" else counts / D.CLEAR[2]) / A
            cells.append(e)
            if "rebuild" not in name and "column-run-1" not in name and "other lamp" not in name:
                tot[od].append(e)
        print(f"  {name:78s} " + "  ".join(f"{100 * e:5.1f} %" for e in cells))
    cs = {r: cary_spread(draws[r]) for r in (1, 2)}
    print(f"  {'Cary replicate spread (median sd/mean: run 1 %.2f %%, run 2 %.2f %%)' % (100 * cs[1], 100 * cs[2]):78s} "
          + "  ".join(f"{100 * cs[2]:5.1f} %" for _ in range(3)))
    for od in tot:
        tot[od].append(cs[2])
    labels = {"measured": "October labels as measured", "same_day": "same-day reads only", "scaled": "labels scaled from 2.22"}
    print("  curve choice (October label sets), median error on column-run-2: " + ", ".join(
        f"{labels[x]} {100 * st.median(abs(D.october_curve(x)[0] * d.A ** D.october_curve(x)[1] / d.od - 1) for d in draws[2]):.1f} %"
        for x in labels))
    lamp_off = {r: sum(D.minutes_after_lamp_on(r, d.t) is None for d in ds) for r, ds in draws.items()}
    print(f"  draws taken with the lamp off: column-run-1 {lamp_off[1]} of {len(draws[1])}, "
          f"column-run-2 {lamp_off[2]} of {len(draws[2])}")
    print("  root-sum-square of the within-run terms (column-run-2 noise, setup clear, lamp-off clear, Cary): " +
          ", ".join(f"OD {od}: {100 * math.sqrt(sum(e * e for e in v)):.1f} %" for od, v in tot.items()))
    for r, ds in draws.items():
        e = [k * d.A ** p / d.od - 1 for d in ds]
        print(f"  observed, October curve on column-run-{r}: median |err| {100 * st.median(abs(x) for x in e):.1f} %, "
              f"rms {100 * math.sqrt(st.mean(x * x for x in e)):.1f} %")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.2, 3.0), gridspec_kw={"wspace": 0.3}, sharey=True)
    for r, ds in draws.items():
        c = style.RUN_COLOR[r]
        kw = dict(s=18, color=c, edgecolor="white", linewidth=0.6, zorder=3, label=f"Column-run-{r}")
        ax1.scatter([(d.t - RUN_START[r]).total_seconds() / 86400 for d in ds], [ratio(d, curve) for d in ds], **kw)
        ax2.scatter([d.od for d in ds], [ratio(d, curve) for d in ds], **kw)
    for ax in (ax1, ax2):
        ax.axhline(1, color=style.INK2, linewidth=0.8)
    ax1.set_xlabel("Days since inoculation (run 2) or test start (run 1)")
    ax1.set_ylabel("Attenuation / October curve's")
    ax2.set_xlabel("Cary OD750")
    ax1.legend(loc="upper right")
    ax1.set_title("a", loc="left", fontweight="bold")
    ax2.set_title("b", loc="left", fontweight="bold")
    print("\nfigure:", style.save(fig, "october_transfer"))


if __name__ == "__main__":
    main()
