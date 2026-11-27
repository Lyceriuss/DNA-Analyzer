"""The second tier of imputed calls (genome/impute.py SECOND, cluster_analysis/inheritance/predict.py): calls measured
80-90% right, used by the trait scores only when a profile turns it on. Made-up numbers, no person's data."""
import unittest

from cluster_analysis.inheritance import predict
from genome import impute


class CalibrateTest(unittest.TestCase):
    def rows(self):
        # (truth, imputed, gp, af): common calls at GP 0.99, and some at 0.85 that only the second table may count
        out = [(0, 0, 0.995, 0.3)] * 200 + [(1, 1, 0.995, 0.3)] * 150 + [(1, 0, 0.995, 0.3)] * 2
        out += [(0, 0, 0.85, 0.3)] * 85 + [(1, 0, 0.85, 0.3)] * 15     # 85% right among GP 0.80-0.90 non-carriers
        out += [(0, 0, 0.7, 0.3)] * 50                                  # under 0.80: in no table
        return out

    def test_second_band_kept_apart(self):
        cal = impute.calibrate(self.rows(), 0.9)
        base = impute.calibrate([r for r in self.rows() if r[2] >= 0.9], 0.9)
        self.assertEqual(cal["cells"], base["cells"])            # the CSV's tiers and the page's figures don't move
        self.assertEqual(cal["sensitivity"], base["sensitivity"])
        sec = cal["second"]["cells"]
        self.assertEqual(sec["common|0.80|noncarrier"], {"n": 100, "right": 85, "rate": 0.85})
        self.assertFalse(any("0.70" in k for k in sec))


class CopiesTest(unittest.TestCase):
    v = {"rsid": "rs1", "ref": "A", "alt": "G", "allele": "G"}

    def test_second_calls_only_when_marked(self):
        self.assertIsNone(predict.copies({"genotype": "AG", "tier": "low"}, self.v))
        self.assertEqual(predict.copies({"genotype": "AG", "tier": "second", "second": True}, self.v), 1)
        self.assertEqual(predict.copies({"genotype": "GG", "tier": "high"}, self.v), 2)

    def test_dosage_counts_the_effect_allele(self):
        self.assertAlmostEqual(predict.copies({"ref": "A", "alt": "G", "ds": 0.16}, self.v), 0.16)
        self.assertAlmostEqual(predict.copies({"ref": "A", "alt": "G", "ds": 0.16}, dict(self.v, allele="A")), 1.84)

    def test_scoring_of(self):
        self.assertEqual(predict.scoring_of({}), "calls")
        self.assertEqual(predict.scoring_of({"scoring": "second"}), "second")
        self.assertEqual(predict.scoring_of({"scoring": "second", "lite": True}), "calls")   # no imputation, no tier
        self.assertEqual(predict.scoring_of({"scoring": "dosage"}), "calls")                 # not a profile choice

    def test_person_scores_count_the_second_tier(self):
        m = {"id": "T", "trait": "t", "category": "c", "study": "s", "pmid": "1", "author": "a", "year": 2020, "n": 1000,
             "kind": "m", "variants": [{"rsid": f"rs{i}", "gene": "G", "allele": "G", "ref": "A", "alt": "G", "w": 0.1,
                                        "freq": 0.3} for i in range(6)]}
        calls = {f"rs{i}": {"genotype": "AG", "tier": "high"} for i in range(4)}
        calls["rs4"] = {"genotype": "GG", "tier": "second", "second": True}
        rows = predict.person_scores([m], calls)
        self.assertEqual((rows[0]["used"], rows[0]["used_second"]), (5, 1))


if __name__ == "__main__":
    unittest.main()
