"""The paper's three Validation figures: each run's growth, and each run's calibration.

    .venv/bin/python figures.py

growth_run1: column-run-1's reading per burst and its Cary OD750, from the growth test's start to the stall.
growth_run2: column-run-2's reading per burst, its air level and its Cary OD750, from inoculation to the end.
calibration: Cary OD750 against attenuation with each run's own power law, and each draw's leave-one-out error.
Lamp-off periods are shaded, from each burst's supply (the lamp shared it).
"""
import numpy as np

import calibration
import data as D
import style
from style import plt

LAMP_ON_MV = 4780.0
SHADE = "#f2f2f2"


def days(t, start):
    return (t - start).total_seconds() / 86400


def lamp_off_spans(run, start, end):
    spans, off_from = [], None
    for t, on in D.lamp_switches(run):
        if not on and off_from is None:
            off_from = days(t, start)
        elif on and off_from is not None:
            spans.append((off_from, days(t, start)))
            off_from = None
    if off_from is not None:
        spans.append((off_from, days(end, start)))
    return [(max(x0, 0.0), x1) for x0, x1 in spans if x1 > 0]


def shade_lamp_off(axes, run, start, end):
    for ax in axes:
        for x0, x1 in lamp_off_spans(run, start, end):
            ax.axvspan(x0, x1, color=SHADE, linewidth=0, zorder=0)


def plotted(draws):
    """Every Cary read but the one the notes exclude as a different sample (11-30 22:30, 0.0339)."""
    return [d for d in draws if d.caveat != "excluded in the notes"]


def cary(ax, draws, start, run):
    """Filled: a draw the run's calibration uses. Hollow: one it doesn't (a caveat, or no burst within 16 min)."""
    draws = plotted(draws)
    clean = [d for d in draws if not d.caveat and d.level is not None]
    flagged = [d for d in draws if d.caveat or d.level is None]
    kw = dict(s=20, marker=style.RUN_MARKER[run], zorder=3)
    ax.scatter([days(d.t, start) for d in clean], [d.od for d in clean], color=style.RUN_COLOR[run], **kw,
               label="In the calibration")
    ax.scatter([days(d.t, start) for d in flagged], [d.od for d in flagged], facecolor="white",
               edgecolor=style.RUN_COLOR[run], linewidth=0.9, **kw, label="Not in the calibration")
    ax.set_ylabel("Cary OD750")
    ax.legend(loc="lower right")


def readings(ax, bursts, start, color, attr="level"):
    ok = [b for b in bursts if b.verdict == "ok" and getattr(b, attr) is not None]
    ax.plot([days(b.t, start) for b in ok], [getattr(b, attr) for b in ok], ".", markersize=2, color=color)


def vline(axes, x, text, top_ax, style_=(0, (2, 2))):
    for ax in axes:
        ax.axvline(x, color=style.INK2, linewidth=0.7, linestyle=style_)
    top_ax.text(x, top_ax.get_ylim()[1], f" {text}", va="top", fontsize=7, color=style.INK2)


def growth_run1():
    start = D.RUN1_START
    bs = D.run1_bursts()
    fig, (a, b) = plt.subplots(2, 1, figsize=(7.2, 4.6), sharex=True, gridspec_kw={"hspace": 0.25})
    shade_lamp_off((a, b), 1, start, D.RUN1_STALL)
    readings(a, bs, start, style.BLUE)
    a.set_ylabel("Reading (counts)")
    cary(b, D.run1_draws(unpaired=True), start, 1)
    for i, u in enumerate(D.RUN1_TOPUPS):
        vline((a,), days(u, start), "DI top-ups" if i == 0 else "", a)
    vline((a, b), days(D.RUN1_STALL, start), "stall", a, "-")
    b.set_xlabel("Days from the growth test's start, 11-08 10:20 (lamp off shaded)")
    style.panel(a, "a")
    style.panel(b, "b")
    return style.save(fig, "growth_run1")


POWER_CUTS = [(D.dt.datetime(2026, 12, 10, 19, 30), D.dt.datetime(2026, 12, 11, 4, 40)),
              (D.dt.datetime(2026, 12, 11, 23, 45), D.dt.datetime(2026, 12, 12, 3, 2)),
              (D.dt.datetime(2026, 12, 14, 18, 0), D.dt.datetime(2026, 12, 14, 18, 30))]  # run record, 2026-11-30


def growth_run2():
    start = D.RUN2_START
    bs = D.run2_bursts()
    fig, (a, b, c) = plt.subplots(3, 1, figsize=(7.2, 6.0), sharex=True, gridspec_kw={"hspace": 0.25})
    shade_lamp_off((a, b, c), 2, start, D.RUN2_END)
    readings(a, bs, start, style.ORANGE)
    a.set_ylabel("Reading (counts)")
    readings(b, bs, start, style.INK2, "air")
    b.set_ylabel("Air level (counts)")
    cary(c, [d for d in D.run2_draws(unpaired=True) if d.t <= D.RUN2_END], start, 2)
    for ax in (a, b, c):
        for t0, t1 in POWER_CUTS:
            ax.axvspan(days(t0, start), days(t1, start), facecolor="none", edgecolor=style.GREY, hatch="////",
                       linewidth=0, zorder=0)
    a.text(days(POWER_CUTS[0][0], start), a.get_ylim()[1], " power cut", va="top", fontsize=7, color=style.INK2)
    vline((a, b), days(D.RUN2_EARLY_END, start), "fouling from 12-06", a)
    c.set_xlabel("Days from inoculation, 11-30 22:07 (lamp off shaded, power cuts hatched)")
    for ax, k in zip((a, b, c), "abc"):
        style.panel(ax, k)
    return style.save(fig, "growth_run2")


def calibration_fig():
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.2, 3.2), gridspec_kw={"wspace": 0.32})
    for r in (1, 2):
        color, marker = style.RUN_COLOR[r], style.RUN_MARKER[r]
        draws = D.run1_draws() if r == 1 else D.run2_draws()
        clean = D.clean(draws)
        k, p = D.fit_power([d.A for d in clean], [d.od for d in clean])
        x = np.linspace(min(d.A for d in clean) * 0.9, max(d.A for d in clean) * 1.05, 100)
        a.scatter([d.A for d in clean], [d.od for d in clean], s=20, marker=marker, color=color, zorder=3,
                  label=f"{style.RUN_NAME[r]}")
        flagged = [d for d in plotted(draws) if d.caveat]
        a.scatter([d.A for d in flagged], [d.od for d in flagged], s=20, marker=marker, facecolor="white",
                  edgecolor=color, linewidth=0.9, zorder=3)
        a.plot(x, k * x ** p, color=color, linewidth=1.5, zorder=4)
        e = calibration.loo(clean)
        b.scatter([d.od for d, _ in e], [100 * x for _, x in e], s=20, marker=marker, color=color, zorder=3,
                  label=style.RUN_NAME[r])
    a.scatter([], [], s=20, facecolor="white", edgecolor=style.INK2, linewidth=0.9, label="Not in the fit")
    a.plot([], [], color=style.INK2, linewidth=1.5, label="Run's own power law")
    a.set_xlabel("Attenuation A = −ln(reading / clear)")
    a.set_ylabel("Cary OD750")
    a.legend(loc="upper left")
    b.axhline(0, color=style.INK2, linewidth=0.6)
    b.set_xlabel("Cary OD750")
    b.set_ylabel("Leave-one-out error, " + style.ERR_LABEL)
    b.legend(loc="lower right")
    style.panel(a, "a")
    style.panel(b, "b")
    return style.save(fig, "calibration_in_run")


if __name__ == "__main__":
    for f in (growth_run1, growth_run2, calibration_fig):
        print(f())
