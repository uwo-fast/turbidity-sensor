"""Load every dataset the paper uses into plain records, with each exclusion in one place.

Times are local (EST, UTC-5), naive. A draw keeps every Cary read, flagged with `caveat` instead of dropped, so each
analysis says which it leaves out.
"""
import csv
import datetime as dt
import functools
import glob
import gzip
import math
import pathlib
import statistics as st
from dataclasses import dataclass, field

ROOT = pathlib.Path(__file__).resolve().parents[1]
BENCH = ROOT / "data" / "bench"
EST = dt.timedelta(hours=5)

# Clear readings each run is referenced to: DI through the run's own line, lamp off (run 1: 11-06 23:41-00:34 after
# reopening the case, notes 2026-11-05; run 2: the setup DI clear, 41 bursts, notes 2026-11-30).
CLEAR = {1: 854.1, 2: 843.4}
# Supply basis. The Nano's ADC reference is its supply, and in the runs the lamp shared it, so a reading depends on the
# supply as well as the sample. Every reading is referred to VREF, the supply the October series was read at (4752-4772 mV
# in data/bench/2026-10-29/per_head/), at the rate measured by the deliberate lamp flips of the 12-16/17 bench series,
# which grows with density (bench_flips()). The clear readings were taken lamp off, at these supplies:
VREF = 4760.0
CLEAR_VCC = {1: 4635.0, 2: 4712.0}  # run 1: algae-run-1b raw, 11-07 04:41-05:35 UTC; run 2: setup/clear-ref raw
BENCH_CLEAR = 868.23  # the bench series' blank, lamp on (bench-dilution-2026-12-16.csv)
PAIR_S = 16 * 60  # a draw is paired with the ok bursts within 16 min of it
RUN1_TOPUPS = [dt.datetime(2026, 11, 9, 19, 38), dt.datetime(2026, 11, 11, 21, 54), dt.datetime(2026, 11, 14, 0, 26)]
RUN1_FIT_END = dt.datetime(2026, 11, 12)  # R1c: the run's own fit uses caveat-free reads before this
RUN1_START = dt.datetime(2026, 11, 8, 10, 20)
RUN1_STALL = dt.datetime(2026, 11, 15, 8, 34)
RUN2_START = dt.datetime(2026, 11, 30, 22, 7)
RUN2_EARLY_END = dt.datetime(2026, 12, 6, 12)  # before fouling (air step 12-06/07)
RUN2_PLATEAU = dt.datetime(2026, 12, 13)
RUN2_END = dt.datetime(2026, 12, 15, 23, 2)  # the rig stopped at 23:01:42
RUN2_ABORTED = {"2026-12-03 10:46", "2026-12-11 04:40", "2026-12-15 18:30"}  # link losses, and the first burst after the 12-11 outage


def rows(path):
    with open(path, newline="") as fh:
        return list(csv.DictReader(fh))


def local(utc):
    return (dt.datetime.fromisoformat(utc) - EST).replace(tzinfo=None)


@functools.cache
def bench_flips():
    """Each deliberate lamp flip of the 12-16/17 bench series: the ok bursts either side of a supply change of more than
    60 mV, one minute apart, so the sample is the same. Returns [(A before, counts per mV)], A against BENCH_CLEAR."""
    d = BENCH / "2026-11-30/rig-data/algae-run-2-bench"
    vcc = {}
    with gzip.open(next(d.glob("raw-*.csv.gz")), "rt", newline="") as fh:
        for r in csv.DictReader(fh):
            if r["phase"] == "burst":
                vcc.setdefault(r["burst"], []).append(int(r["vcc_mv"]))
    bs = [(local(r["time_utc"]), float(r["sample_level"]), st.mean(vcc[r["burst"]]))
          for r in rows(d / "summary.csv") if r["verdict"] == "ok" and r["sample_level"]]
    out = []
    for (t0, l0, v0), (t1, l1, v1) in zip(bs, bs[1:]):
        if abs(v1 - v0) > 60 and (t1 - t0).total_seconds() <= 90:
            out.append((attenuation(l0, BENCH_CLEAR), (l1 - l0) / (v1 - v0)))
    return sorted(out)


def supply_rate(A):
    """Counts per mV at attenuation A, interpolated between the bench flips and held flat beyond them."""
    f = bench_flips()
    if A <= f[0][0]:
        return f[0][1]
    for (a0, r0), (a1, r1) in zip(f, f[1:]):
        if A <= a1:
            return r0 + (r1 - r0) * (A - a0) / (a1 - a0)
    return f[-1][1]


def clear_c(run):
    return CLEAR[run] - supply_rate(0.0) * (CLEAR_VCC[run] - VREF)


def level_c(b, run):
    return b.level - supply_rate(attenuation(b.level, clear_c(run))) * (b.vcc - VREF)


def attenuation(level, clear):
    return -math.log(level / clear)


@dataclass
class Burst:
    t: dt.datetime
    level: float | None
    air: float | None
    verdict: str
    std: float | None = None
    id: str = ""
    vcc: float | None = None  # mean supply (mV) over the burst's rows, from the raw log


@dataclass
class Draw:
    run: int
    t: dt.datetime
    od: float
    reads: list = field(default_factory=list)
    caveat: str = ""
    level: float | None = None  # mean of the paired ok bursts
    air: float | None = None
    n: int = 0
    level_c: float | None = None  # the same bursts, supply-corrected

    @property
    def A(self):
        return attenuation(self.level, CLEAR[self.run])

    @property
    def A_c(self):
        return attenuation(self.level_c, clear_c(self.run))


@functools.cache
def supply(run):
    """Mean vcc_mv over each burst's rows in the raw logs, by burst id."""
    d = BENCH / ("2026-11-05/rig-data/algae-run-1c" if run == 1 else "2026-11-30/rig-data/algae-run-2")
    acc = {}
    for path in sorted(d.glob("raw-*.csv.gz")):
        with gzip.open(path, "rt", newline="") as fh:
            for r in csv.DictReader(fh):
                if r["phase"] == "burst":
                    a = acc.setdefault(r["burst"], [0, 0])
                    a[0] += int(r["vcc_mv"])
                    a[1] += 1
    return {b: s / n for b, (s, n) in acc.items()}


def _bursts(path, start=None, end=None, aborted=(), run=None):
    vcc = supply(run)
    out = []
    for r in rows(path):
        t = local(r["time_utc"])
        if (start and t < start) or (end and t >= end):
            continue
        verdict = "aborted" if t.strftime("%Y-%m-%d %H:%M") in aborted else r["verdict"]
        f = lambda k: float(r[k]) if r[k] else None
        out.append(Burst(t, f("sample_level"), f("air_level"), verdict, f("sample_std"), r["burst"], vcc.get(r["burst"])))
    return out


@functools.cache
def run1_bursts():
    """Column-run-1's growth test, 11-08 10:20 to the stall, from the 11-24 re-pick (the picks behind
    figures/growth_test_sensor.csv, which holds the same 665 bursts rounded to the minute)."""
    return _bursts(BENCH / "2026-11-05/rig-data/picked-algae-run-1c.csv", RUN1_START, RUN1_STALL, run=1)


@functools.cache
def run2_bursts():
    return _bursts(BENCH / "2026-11-30/rig-data/picked-algae-run-2.csv", aborted=RUN2_ABORTED, run=2)


@functools.cache
def lamp_switches(run):
    """[(time, on)] for every lamp switch, from the supply: a change of more than 100 mV between consecutive bursts that
    holds for the next one. A rise turns the lamp on, a fall turns it off; the threshold can't be a fixed voltage,
    because after the 11-14 USB bump column-run-1's whole supply sat about 150 mV lower. Across a gap in the data
    longer than 30 min (the power cuts of 12-10, 12-11/12 and 12-14) a lamp-off is put at the start of the gap, since
    the cut took the lamp down; otherwise a switch is put midway between the two bursts. Column-run-1 uses every burst
    of algae-run-1c, so the lamp-on before the growth test's 10:20 start counts; column-run-2's first lamp-on came
    before the rig started, and is taken from the setup log with the inoculation (setup/medium)."""
    if run == 1:
        bs = _bursts(BENCH / "2026-11-05/rig-data/picked-algae-run-1c.csv", end=RUN1_STALL, run=1)
    else:
        bs = run2_bursts()
    bs = sorted((b for b in bs if b.vcc), key=lambda b: b.t)
    out = []
    if run == 2:
        prev = None
        for r in rows(BENCH / "2026-11-30/setup/medium/raw-20261201.csv"):
            v = int(r["vcc_mv"])
            if prev is not None and v - prev[1] > 100:
                out.append((prev[0], True))
                break
            prev = (local(r["time_utc"]), v)
    for prev, b, nxt in zip(bs, bs[1:], bs[2:]):
        step = b.vcc - prev.vcc
        if abs(step) > 100 and abs(nxt.vcc - b.vcc) < 50:
            gap = (b.t - prev.t).total_seconds()
            t = prev.t + dt.timedelta(minutes=1) if gap > 30 * 60 and step < 0 else prev.t + (b.t - prev.t) / 2
            out.append((t, step > 0))
    return tuple(out)


def _pair(draw, bursts, topups=()):
    near = [b for b in bursts if b.verdict == "ok" and abs((b.t - draw.t).total_seconds()) <= PAIR_S
            and not any(min(b.t, draw.t) < u < max(b.t, draw.t) for u in topups)]
    if near:
        draw.level = st.mean(b.level for b in near)
        airs = [b.air for b in near if b.air is not None]
        draw.air = st.mean(airs) if airs else None
        draw.n = len(near)
        draw.level_c = st.mean(level_c(b, draw.run) for b in near)  # supply-consistent sensitivity only
    return draw


@functools.cache
def run1_draws(unpaired=False):
    """Column-run-1's Cary reads, caveats as recorded in growth_test_cary.csv."""
    out = []
    for r in rows(BENCH / "2026-11-05/figures/growth_test_cary.csv"):
        d = Draw(1, dt.datetime.strptime(r["time_local"], "%Y-%m-%d %H:%M"), float(r["mean_od750"]),
                 [float(v) for v in r["reads_multiplied_back"].split()], r["note"])
        _pair(d, run1_bursts(), RUN1_TOPUPS + [t for t, _ in lamp_switches(1)])
        if d.level is not None or unpaired:
            out.append(d)
    return _lamp_on_caveat(out)


def _run2_caveat(r):
    n = r["notes"].lower()
    if "exclud" in n:
        return "excluded in the notes"
    if "redo" in n:
        return "flagged for redo"
    if "after cleaning" in n:
        return "after the 12-16 cleaning"
    if r["dilution_sample_to_di"] == "undiluted" and r["drawn_local"] == "2026-12-01 22:46":
        return "undiluted read above OD 0.3 (the 1:1 read is used)"
    return ""


@functools.cache
def run2_draws(unpaired=False):
    """Column-run-2's Cary reads; the caveat names why the ledger leaves a read out."""
    out = []
    for r in rows(BENCH / "2026-11-30/cary-od750.csv"):
        reads = [float(r[k]) * (float(r["od750"]) / st.mean(float(r[j]) for j in ("r1", "r2", "r3") if r[j]))
                 for k in ("r1", "r2", "r3") if r[k]]
        d = Draw(2, dt.datetime.fromisoformat(r["drawn_local"]), float(r["od750"]), reads, _run2_caveat(r))
        same = [x for x in out if x.t == d.t and x.caveat == d.caveat]
        if same:  # one draw read at two dilutions (12-12 15:50): the notes average them
            x = same[0]
            x.od = (x.od * len(x.reads) + d.od * len(d.reads)) / (len(x.reads) + len(d.reads))
            x.reads += d.reads
            continue
        _pair(d, run2_bursts(), [t for t, _ in lamp_switches(2)])
        if d.level is not None or unpaired:
            out.append(d)
    return _lamp_on_caveat(out)


LAMP_ON_EXCLUDE_MIN = 90  # the run-2 plan's rule: no Cary draw within 90 min after the lamp comes on, both runs


def minutes_after_lamp_on(run, t):
    """Minutes since the lamp came on, or None while it is off."""
    sw = [(s, on) for s, on in lamp_switches(run) if s <= t]
    return (t - sw[-1][0]).total_seconds() / 60 if sw and sw[-1][1] else None


def _lamp_on_caveat(draws):
    for d in draws:
        m = minutes_after_lamp_on(d.run, d.t)
        if not d.caveat and m is not None and m <= LAMP_ON_EXCLUDE_MIN:
            d.caveat = f"{m:.0f} min after lamp on"
    return draws


def clean(draws):
    return [d for d in draws if not d.caveat]


def _median_col(path, col):
    return st.median(float(r[col]) for r in rows(path))


@functools.cache
def october_series(channel="a2"):
    """The 10-29 dilution series of growing culture, read through a tube case: clear (supernatant) and each level's
    mean of its fills' medians. Returns (clear, {level: counts})."""
    d = BENCH / "2026-10-29"
    col = f"adc_counts_{channel}"
    clear = st.mean(_median_col(f, col) for f in glob.glob(str(d / "53_supp_clear*.csv")))
    levels = {}
    for lvl in ("c0063", "c0125", "c0250", "c0500", "c1000", "c2000", "c4000"):
        files = glob.glob(str(d / f"54_alg_{lvl}_*.csv"))
        levels[lvl] = st.mean(_median_col(f, col) for f in files)
    return clear, levels


# OD labels for the October levels (B9): measured Cary reads (cary50_od750.md), the same-day reads, and labels scaled
# from 2.22
OCTOBER_OD = {
    "measured": {"c0063": 0.278, "c0125": 0.556, "c0250": 1.06, "c0500": 1.97},
    "same_day": {"c0063": 0.2786, "c0125": 0.5301},
    "scaled": {"c0063": 0.278, "c0125": 0.556, "c0250": 1.11, "c0500": 2.22, "c1000": 4.45},
}


@functools.cache
def december_series():
    """The 12-16 bench series from stationary culture through column-run-2's cleaned line.
    Returns ({'on': clear, 'off': clear}, [(level, od, on, off)])."""
    rs = rows(BENCH / "2026-11-30/bench-dilution-2026-12-16.csv")
    blank = next(r for r in rs if r["level"] == "blank")
    pts = [(r["level"], float(r["od750"]), float(r["sensor_lamp_on"]), float(r["sensor_lamp_off"]))
           for r in rs if r["level"] != "blank" and r["sensor_lamp_on"]]
    return {"on": float(blank["sensor_lamp_on"]), "off": float(blank["sensor_lamp_off"])}, pts


def fit_power(A, od):
    """OD = k * A**p by least squares in log-log; returns (k, p)."""
    xs, ys = [math.log(a) for a in A], [math.log(o) for o in od]
    mx, my = st.mean(xs), st.mean(ys)
    p = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    return math.exp(my - p * mx), p


def october_curve(labels="measured"):
    clear, lv = october_series()
    ods = OCTOBER_OD[labels]
    return fit_power([attenuation(lv[k], clear) for k in ods], list(ods.values()))


def december_curve(lamp="on"):
    clear, pts = december_series()
    i = 2 if lamp == "on" else 3
    return fit_power([attenuation(p[i], clear[lamp]) for p in pts], [p[1] for p in pts])
