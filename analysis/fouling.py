"""Test 1 (README): can the air reading correct column-run-2's fouling?

The clear reference for each draw is scaled by the air factor: the mean air level of the draw's paired bursts over the
median air level of the same lamp state from 12-01 to 12-05, before the film. The October curve is then applied with
the fixed and with the scaled clear, on the published basis (the run's lamp-off DI clear, readings as logged).

    .venv/bin/python fouling.py
"""
import datetime as dt
import math
import statistics as st

import data as D
import style
from style import plt

LAMP_ON_MV = 4780.0
BASE = (dt.datetime(2026, 12, 1), dt.datetime(2026, 12, 6))
FOULING_FROM = dt.datetime(2026, 12, 6, 12)


def paired(d):
    return [b for b in D.run2_bursts() if b.verdict == "ok" and abs((b.t - d.t).total_seconds()) <= D.PAIR_S]


def baseline_air():
    out = {}
    for on in (True, False):
        out[on] = st.median(b.air for b in D.run2_bursts() if b.verdict == "ok" and b.air is not None
                            and BASE[0] <= b.t < BASE[1] and (b.vcc > LAMP_ON_MV) == on)
    return out


def factor(d, base):
    bs = [b for b in paired(d) if b.air is not None]
    return st.mean(b.air / base[b.vcc > LAMP_ON_MV] for b in bs) if bs else None


def main():
    base = baseline_air()
    print(f"baseline air 12-01 to 12-05: lamp on {base[True]:.1f}, lamp off {base[False]:.1f}")
    k, p = D.october_curve()
    rows = []
    for d in D.clean(D.run2_draws()):
        f = factor(d, base)
        cl = D.CLEAR[2]
        pred = lambda clear: k * D.attenuation(d.level, clear) ** p / d.od - 1
        rows.append((d, f, pred(cl), pred(cl * f)))

    def summary(sel, i):
        e = [r[i] for r in sel]
        return f"median |err| {100 * st.median(abs(x) for x in e):4.1f} %, {100 * min(e):+4.0f} to {100 * max(e):+4.0f} %"
    for name, sel in (("before 12-06 12:00", [r for r in rows if r[0].t < FOULING_FROM]),
                      ("after, the fouling", [r for r in rows if r[0].t >= FOULING_FROM])):
        print(f"\n{name} (n {len(sel)}), air factor {min(r[1] for r in sel):.3f} to {max(r[1] for r in sel):.3f}")
        for label, i in (("fixed clear", 2), ("clear x air factor", 3)):
            print(f"  {label:44s} {summary(sel, i)}")
    print("\nper draw: time, OD, air factor, error with the fixed clear / the scaled clear (%)")
    for d, f, a, b in rows:
        print(f"  {d.t:%m-%d %H:%M} {d.od:5.2f} {f:.3f} {100 * a:+6.1f} {100 * b:+6.1f}")

    # end-of-run check: the factor against the fouled line's measured DI clear, lamp off (R2d, R2e)
    end = [b for b in D._bursts(D.BENCH / "2026-11-30/rig-data/algae-run-2-end/summary.csv", run=None)
           if b.verdict == "ok" and dt.datetime(2026, 12, 15, 23, 50) <= b.t < dt.datetime(2026, 12, 16, 0, 9)]
    print(f"\nfouled line, DI, lamp off (12-15 23:50 to 00:09, n {len(end)}): clear {st.median(b.level for b in end):.1f}, "
          f"air {st.median(b.air for b in end):.1f}; factor {st.median(b.air for b in end) / base[False]:.3f}")

    fig, ax = plt.subplots(figsize=(7.2, 3.0))
    t = [(r[0].t - D.RUN2_START).total_seconds() / 86400 for r in rows]
    for x, r in zip(t, rows):
        ax.plot([x, x], [100 * r[2], 100 * r[3]], color=style.GREY, linewidth=0.6, zorder=2)
    ax.scatter(t, [100 * r[2] for r in rows], s=18, marker=style.RUN_MARKER[2], color=style.ORANGE, zorder=3,
               label="Fixed clear, 843.4")
    ax.scatter(t, [100 * r[3] for r in rows], s=22, marker="x", color=style.INK, linewidth=0.9, zorder=3,
               label="Clear scaled by the air factor")
    ax.axhline(0, color=style.INK2, linewidth=0.6)
    x0 = (FOULING_FROM - D.RUN2_START).total_seconds() / 86400
    ax.axvline(x0, color=style.INK2, linewidth=0.8, linestyle=(0, (4, 3)))
    ax.text(x0, ax.get_ylim()[1], " fouling from 12-06", va="top", fontsize=7, color=style.INK2)
    ax.set_xlabel("Days from inoculation, column-run-2, 11-30 22:07")
    ax.set_ylabel("October-curve error,\n" + style.ERR_LABEL)
    ax.legend(loc="upper right")
    print("\nfigure:", style.save(fig, "fouling"))


if __name__ == "__main__":
    main()
