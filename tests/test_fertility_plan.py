"""The starting-age model's pieces (cluster_analysis/fertility/report/estimates.py): odds ratios on a probability, a
hazard ratio on the menopause distribution before an age, and the chance of a baby falling with the starting age.
No personal data: a made-up conception model and menopause distribution."""
import unittest

import numpy as np

from cluster_analysis.fertility.report import estimates as E

MODEL = {"fecundability": 0.23, "kappa": 4.37,
         "decline": [[20, 1.0], [30, 0.9], [35, 0.75], [40, 0.5], [45, 0.2]],
         "loss": [[20, 0.1], [30, 0.12], [35, 0.18], [40, 0.33], [45, 0.5]],
         "sterility": [[20, 0.01], [30, 0.04], [35, 0.08], [40, 0.25], [45, 0.6], [50, 0.95]]}


class TestPlanPieces(unittest.TestCase):
    def test_odds_times(self):
        self.assertAlmostEqual(E.odds_times(0.2, 1.0), 0.2)
        self.assertAlmostEqual(E.odds_times(0.5, 2.0), 2 / 3)
        self.assertGreater(E.odds_times(0.1, 1.75), 0.1)

    def test_hazard_before_an_age_moves_menopause_earlier(self):
        d = E.norm_([E.pdf((a - 51) / 4) for a in E.AGES])
        d2 = E.hr_before(d, 1.28, 45)
        self.assertAlmostEqual(float(np.sum(d2)), 1.0, places=6)
        self.assertGreater(E.by(np.cumsum(d2), 45), E.by(np.cumsum(d), 45))
        self.assertAlmostEqual(E.by(np.cumsum(d2), 40), 1 - (1 - E.by(np.cumsum(d), 40)) ** 1.28, places=3)

    def test_chance_falls_with_age_and_with_a_lower_monthly_chance(self):
        c, ster = E.Chance(MODEL), E.sterile(MODEL)
        ages = [25, 30, 35, 40]
        base = [c(a, 48, ster) for a in ages]
        self.assertEqual(base, sorted(base, reverse=True))
        lower = [c(a, 48, ster, 0.72, 1.44) for a in ages]
        self.assertTrue(all(x < y for x, y in zip(lower, base)))

    def test_endometriosis_ratio_reproduces_the_relative_risk(self):
        c, ster = E.Chance(MODEL), E.sterile(MODEL)
        r = E.endo_ratio(c, ster, 1.77, 30)
        base = 1 - c(30, 12, ster, 1.0, losses=False)
        self.assertAlmostEqual((1 - c(30, 12, ster, r, losses=False)) / base, 1.77, places=2)


if __name__ == "__main__":
    unittest.main()
