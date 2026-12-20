"""Test 2 (README): is the step at a lamp switch the supply, and does the logged supply remove it?

For every change of more than 60 mV in the bursts' mean supply between consecutive ok bursts, fit a straight line to up
to four bursts on each side at a steady supply and take the jump at the switch. Model the jump as (a + b * level) * dV,
correct every burst to 4700 mV, and recompute the jumps.

    .venv/bin/python supply_step.py
"""
import csv
import gzip
import statistics as st

import numpy as np

import data as D
import style
from style import plt

STEP_MV, SIDE, STEADY_MV, GAP_S, VREF = 60.0, 4, 30.0, 20 * 60, 4700.0


def ok(bursts):
    return sorted((b for b in bursts if b.verdict == "ok" and b.level is not None and b.vcc), key=lambda b: b.t)


def side(bs, i, step):
    """Up to SIDE contiguous bursts from index i walking by step, at a steady supply."""
    out = [bs[i]]
    j = i + step
    while 0 <= j < len(bs) and len(out) < SIDE:
        if abs((bs[j].t - out[-1].t).total_seconds()) > GAP_S or abs(bs[j].vcc - bs[i].vcc) > STEADY_MV:
            break
        out.append(bs[j])
        j += step
    return out


def line(bs, t0, levels):
    x = np.array([(b.t - t0).total_seconds() / 3600 for b in bs])
    y = np.array([levels[id(b)] for b in bs])
    c = np.polyfit(x, y, 1)
    return c, y - np.polyval(c, x)


def jumps(bs, levels):
    out, resid = [], []
    for i in range(1, len(bs)):
        a, b = bs[i - 1], bs[i]
        if (b.t - a.t).total_seconds() > GAP_S or abs(b.vcc - a.vcc) <= STEP_MV:
            continue
        before, after = side(bs, i - 1, -1), side(bs, i, 1)
        if len(before) < 3 or len(after) < 3:
            continue
        t0 = a.t + (b.t - a.t) / 2
        cb, rb = line(before, t0, levels)
        ca, ra = line(after, t0, levels)
        resid += list(rb) + list(ra)
        out.append({"t": t0, "dv": st.mean(x.vcc for x in after) - st.mean(x.vcc for x in before),
                    "jump": ca[1] - cb[1], "level": (ca[1] + cb[1]) / 2})
    # residual sd with the two fitted parameters per side taken out
    dof = len(resid) - 4 * len(out)
    return out, float(np.sqrt(np.sum(np.square(resid)) / dof))


def fit(events):
    """jump = a * dV + b * dV * level, least squares, no intercept."""
    X = np.array([[e["dv"], e["dv"] * e["level"]] for e in events])
    y = np.array([e["jump"] for e in events])
    return np.linalg.lstsq(X, y, rcond=None)[0]


def corrected(bs, a, b):
    return {id(x): x.level - (a + b * x.level) * (x.vcc - VREF) for x in bs}


def within(events, sd):
    return sum(abs(e["jump"]) <= 2 * sd for e in events), len(events)


def control_a1():
    """The control head A1, in DI on the same Nano through column-run-1: its median over each burst's rows."""
    acc = {}
    for path in sorted((D.BENCH / "2026-11-05/rig-data/algae-run-1c").glob("raw-*.csv.gz")):
        with gzip.open(path, "rt", newline="") as fh:
            for r in csv.DictReader(fh):
                if r["phase"] == "burst":
                    acc.setdefault(r["burst"], []).append(float(r["adc_counts_a1"]))
    bs = ok(D.run1_bursts())
    a1 = {id(b): st.median(acc[b.id]) for b in bs}
    ev, sd = jumps(bs, a1)
    s = float(np.linalg.lstsq(np.array([[e["dv"]] for e in ev]), np.array([e["jump"] for e in ev]), rcond=None)[0][0])
    ev_c, sd_c = jumps(bs, {id(b): a1[id(b)] - s * (b.vcc - VREF) for b in bs})
    return ev, sd, s, ev_c, sd_c


def main():
    runs = {1: ok(D.run1_bursts()), 2: ok(D.run2_bursts())}
    raw = {r: jumps(bs, {id(x): x.level for x in bs}) for r, bs in runs.items()}
    allev = raw[1][0] + raw[2][0]
    a, b = fit(allev)
    print(f"model: jump = ({a:+.4f} {b:+.6f} * level) * dV  [counts per mV]; at 850 {a + b * 850:+.4f}, "
          f"at 700 {a + b * 700:+.4f}, at 500 {a + b * 500:+.4f}")
    res = {}
    for r, bs in runs.items():
        ev, sd = raw[r]
        dv = [e["dv"] for e in ev]
        print(f"\ncolumn-run-{r}: {len(ev)} supply steps over {STEP_MV:.0f} mV (dV {min(dv):+.0f} to {max(dv):+.0f} mV); "
              f"burst-to-burst scatter {sd:.2f} counts")
        n_in, n = within(ev, sd)
        print(f"  raw jumps: {min(e['jump'] for e in ev):+.2f} to {max(e['jump'] for e in ev):+.2f} counts; "
              f"within 2 x scatter {n_in}/{n}")
        own = fit(ev)
        other = fit(raw[3 - r][0])
        for label, (ca, cb) in (("both runs' model", (a, b)), ("own-run model", own), ("other run's model", other)):
            ev_c, sd_c = jumps(bs, corrected(bs, ca, cb))
            n_in, n = within(ev_c, sd_c)
            print(f"  corrected, {label}: jumps {min(e['jump'] for e in ev_c):+.2f} to {max(e['jump'] for e in ev_c):+.2f}, "
                  f"|jump| median {st.median(abs(e['jump']) for e in ev_c):.2f}; scatter {sd_c:.2f}; "
                  f"within 2 x scatter {n_in}/{n} ({100 * n_in / n:.0f} %)")
            if label == "both runs' model":
                res[r] = (ev, ev_c, sd, sd_c)
        same = sum((e["jump"] > 0) == (e["dv"] > 0) for e in ev)
        print(f"  jump in the supply's direction at {same} of {len(ev)} steps")
        print(f"  raw |jump| median {st.median(abs(e['jump']) for e in ev):.2f}; "
              f"slope of jump on dV alone {np.polyfit(dv, [e['jump'] for e in ev], 1)[0]:+.4f} counts/mV")

    ev, sd, s, ev_c, sd_c = control_a1()
    up = [c["jump"] for e, c in zip(ev, ev_c) if e["dv"] > 0]
    dn = [c["jump"] for e, c in zip(ev, ev_c) if e["dv"] < 0]
    n_in, n = within(ev_c, sd_c)
    print(f"\ncontrol head A1 in DI, column-run-1: {len(ev)} steps, {s:+.4f} counts/mV, scatter {sd:.2f}; corrected: "
          f"median after a rise {st.median(up):+.2f}, after a fall {st.median(dn):+.2f}; within 2 x scatter {n_in}/{n}")
    for r, (ev2, ev2_c, _, _) in res.items():
        up = [c["jump"] for e, c in zip(ev2, ev2_c) if e["dv"] > 0]
        dn = [c["jump"] for e, c in zip(ev2, ev2_c) if e["dv"] < 0]
        print(f"culture head A2, column-run-{r}, corrected: median after a rise {st.median(up):+.2f} (n {len(up)}), "
              f"after a fall {st.median(dn):+.2f} (n {len(dn)})")
    print("\nbench flips, 12-16/17 (the rate data.py corrects with): " +
          ", ".join(f"A {a:.3f}: {r:.3f}" for a, r in D.bench_flips()) + " counts/mV")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.2, 3.1), gridspec_kw={"wspace": 0.35})
    lv = np.linspace(450, 860, 50)
    for r, (ev, ev_c, sd, sd_c) in res.items():
        c, m = style.RUN_COLOR[r], style.RUN_MARKER[r]
        ax1.scatter([e["level"] for e in ev], [e["jump"] / e["dv"] for e in ev], s=18, marker=m, color=c,
                    label=style.RUN_NAME[r], zorder=3)
        ax2.scatter([e["dv"] for e in ev], [e["jump"] for e in ev], s=22, marker="x", color=c, linewidth=0.9, zorder=3)
        ax2.scatter([e["dv"] for e in ev_c], [e["jump"] for e in ev_c], s=18, marker=m, color=c, zorder=3)
    a1, _, s1, a1_c, _ = control_a1()
    ax2.scatter([e["dv"] for e in a1_c], [e["jump"] for e in a1_c], s=18, marker="^", color=style.GREY, zorder=3)
    ax1.plot(lv, a + b * lv, color=style.INK2, linewidth=1.2, label="Fit, both runs")
    ax1.set_xlabel("Reading at the step (counts)")
    ax1.set_ylabel("Step per supply change (counts/mV)")
    ax1.legend(loc="lower left")
    style.panel(ax1, "a")
    scatter = st.mean(sd_c for _, _, _, sd_c in res.values())
    ax2.axhspan(-2 * scatter, 2 * scatter, color="#f2f2f2", linewidth=0, zorder=0)
    ax2.axhline(0, color=style.INK2, linewidth=0.6)
    ax2.set_xlabel("Supply change at the step (mV)")
    ax2.set_ylabel("Step in the reading (counts)")
    style.panel(ax2, "b")
    ax2.scatter([], [], s=22, marker="x", color=style.INK2, label="As logged (culture head)")
    ax2.scatter([], [], s=18, marker="o", color=style.INK2, label="Corrected to 4700 mV")
    ax2.scatter([], [], s=18, marker="^", color=style.GREY, label="Control head A1 in DI, corrected")
    ax2.add_patch(plt.Rectangle((0, 0), 0, 0, color="#f2f2f2", label=f"±2 × burst scatter ({2 * scatter:.1f} counts)"))
    ax2.legend(loc="upper center", bbox_to_anchor=(0.43, 1.0), fontsize=6.5)
    print("\nfigure:", style.save(fig, "supply_step"))


if __name__ == "__main__":
    main()
