import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "analysis"))
from abstats import sample_size_per_group, srm_check, two_proportion_ztest, _chi2_sf  # noqa: E402


class SampleSize(unittest.TestCase):
    def test_matches_proposal(self):
        self.assertEqual(sample_size_per_group(0.30, 0.35, alpha=0.05), 1377)
        self.assertEqual(sample_size_per_group(0.30, 0.35, alpha=0.025), 1667)

    def test_bad_input(self):
        with self.assertRaises(ValueError):
            sample_size_per_group(0.3, 0.3)


class ZTest(unittest.TestCase):
    def test_no_difference(self):
        r = two_proportion_ztest(300, 1000, 300, 1000)
        self.assertAlmostEqual(r["abs_lift"], 0)
        self.assertAlmostEqual(r["p_value"], 1.0)

    def test_clear_win(self):
        r = two_proportion_ztest(300, 2000, 400, 2000)
        self.assertGreater(r["abs_lift"], 0)
        self.assertLess(r["p_value"], 0.001)
        lo, hi = r["ci95"]
        self.assertLess(lo, r["abs_lift"])
        self.assertGreater(hi, r["abs_lift"])


class SRM(unittest.TestCase):
    def test_balanced_split_passes(self):
        self.assertGreater(srm_check([1700, 1650, 1650], [34, 33, 33]), 0.05)

    def test_broken_split_fails(self):
        self.assertLess(srm_check([2000, 1500, 1500], [34, 33, 33]), 0.001)

    def test_chi2_reference_value(self):
        # chi-square of 5.991 with 2 degrees of freedom has p = 0.05
        self.assertAlmostEqual(_chi2_sf(5.991, 2), 0.05, places=3)


if __name__ == "__main__":
    unittest.main()
