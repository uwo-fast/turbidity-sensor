"""The loader's numbers, pinned, so a change to a rule or an input shows up here first.

    .venv/bin/python -m unittest test_data

IDs in brackets are the paper's claims ledger. Where a value differs from the ledger, the comment says which rule moved
it: draws are paired only with bursts on the same side of a DI top-up or a lamp switch; no draw within 90 min after the
lamp came on is used, in either run; column-run-2's 12-12 15:50 draw, read at two dilutions, counts once; and
column-run-2's start sample (11-30 22:35, OD 0.307) is in.
"""
import statistics as st
import unittest

import data as D


def err(curve, draws):
    k, p = curve
    return [k * d.A ** p / d.od - 1 for d in draws]


def median_abs_pct(e):
    return 100 * st.median(abs(x) for x in e)


def loo(draws):
    out = []
    for i, d in enumerate(draws):
        rest = draws[:i] + draws[i + 1:]
        out += err(D.fit_power([r.A for r in rest], [r.od for r in rest]), [d])
    return out


class Analysis(unittest.TestCase):
    def setUp(self):
        self.r1, self.r2 = D.clean(D.run1_draws()), D.clean(D.run2_draws())
        self.early = [d for d in self.r2 if d.t < D.RUN2_EARLY_END]

    def test_draw_counts(self):
        self.assertEqual((len(self.r1), len(self.r2), len(self.early)), (10, 20, 8))

    def test_run1_own_fit(self):  # R1c (7 reads, later reads +0.1 to +2.6 %); 11-08 10:55 and 11-14 09:31 now left out
        fit = [d for d in self.r1 if d.t < D.RUN1_FIT_END]
        k, p = D.fit_power([d.A for d in fit], [d.od for d in fit])
        self.assertEqual((len(fit), round(k, 3), round(p, 3)), (6, 3.709, 0.59))
        later = err((k, p), [d for d in self.r1 if d.t >= D.RUN1_FIT_END])
        self.assertEqual((len(later), round(100 * min(later), 1), round(100 * max(later), 1)), (4, -3.6, 0.7))

    def test_leave_one_out(self):  # R1e 1.9 %, R2g 5.6 % in the ledger
        self.assertEqual(round(median_abs_pct(loo(self.r1)), 1), 2.1)
        self.assertEqual(round(median_abs_pct(loo(self.r2)), 1), 6.7)

    def test_december_curves(self):  # B3, B4
        self.assertEqual([round(x, 3) for x in D.december_curve("on")], [5.751, 0.715])
        self.assertEqual([round(x, 3) for x in D.december_curve("off")], [4.895, 0.632])

    def test_transfer_december(self):  # B5 43 %, B6 25 % in the ledger
        on = D.december_curve("on")
        self.assertEqual(round(median_abs_pct(err(on, self.early))), 49)
        self.assertEqual(round(median_abs_pct(err(on, self.r1))), 25)

    def test_transfer_october(self):  # B9: 4 %, 8 % (−8 to +39), early 19 %
        oc = D.october_curve()
        self.assertEqual([round(x, 3) for x in oc], [4.355, 0.672])
        self.assertEqual(round(median_abs_pct(err(oc, self.r1))), 4)
        e2 = err(oc, self.r2)
        self.assertEqual((round(median_abs_pct(e2)), round(100 * min(e2)), round(100 * max(e2))), (7, -8, 39))
        self.assertEqual(round(median_abs_pct(err(oc, self.early))), 20)

    def test_run2_early_fit(self):  # R2f 3.406 A^0.639 in the ledger
        k, p = D.fit_power([d.A for d in self.early], [d.od for d in self.early])
        self.assertEqual((round(k, 3), round(p, 3)), (3.053, 0.594))


class SupplyBasis(unittest.TestCase):
    """Every reading referred to the October series' supply at the rate the 12-16/17 bench flips measured: a
    sensitivity, not the basis the analyses use."""

    def test_flips(self):
        f = D.bench_flips()
        self.assertEqual(len(f), 8)
        self.assertEqual((round(f[0][1], 3), round(max(r for _, r in f), 3)), (0.019, 0.084))

    def test_clears(self):
        self.assertEqual((round(D.clear_c(1), 1), round(D.clear_c(2), 1)), (856.5, 844.3))

    def test_october_curve_on_one_supply(self):
        oc = D.october_curve()
        e = lambda ds: [oc[0] * d.A_c ** oc[1] / d.od - 1 for d in ds]
        r1, r2 = D.clean(D.run1_draws()), D.clean(D.run2_draws())
        early = [d for d in r2 if d.t < D.RUN2_EARLY_END]
        self.assertEqual([round(median_abs_pct(e(x)), 1) for x in (r1, r2, early)], [4.6, 5.4, 28.8])


class LampSwitches(unittest.TestCase):
    def test_switch_times(self):  # against the run records' switch times
        off2 = [t.strftime("%m-%d %H:%M") for t, on in D.lamp_switches(2) if not on]
        self.assertIn("12-10 19:30", off2)  # the power cut
        self.assertIn("12-14 17:52", off2)  # the 12-14 outage, last burst 17:51
        self.assertEqual(len(D.lamp_switches(1)), 18)
        self.assertEqual(len(D.lamp_switches(2)), 33)
        self.assertEqual(D.lamp_switches(2)[0][0].strftime("%m-%d %H:%M"), "11-30 22:07")  # lamp on at inoculation


if __name__ == "__main__":
    unittest.main()
