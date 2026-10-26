import unittest

from experiment_insight.statistics import two_proportion_test


class TwoProportionTestTests(unittest.TestCase):
    def test_detects_large_positive_lift(self) -> None:
        result = two_proportion_test(
            "checkout-copy",
            "control",
            1000,
            100,
            "treatment",
            1000,
            160,
        )
        self.assertTrue(result.significant)
        self.assertAlmostEqual(result.absolute_lift, 0.06)
        self.assertAlmostEqual(result.relative_lift or 0, 0.60)
        self.assertIn("Ship treatment", result.recommendation)

    def test_inconclusive_result_recommends_more_data(self) -> None:
        result = two_proportion_test(
            "small-test", "control", 20, 4, "treatment", 20, 5
        )
        self.assertFalse(result.significant)
        self.assertIn("Continue experiment", result.recommendation)

    def test_rejects_invalid_counts(self) -> None:
        with self.assertRaises(ValueError):
            two_proportion_test("bad", "a", 5, 6, "b", 5, 1)


if __name__ == "__main__":
    unittest.main()

