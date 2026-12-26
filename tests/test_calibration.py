import unittest

from judgecal.bias import position_bias
from judgecal.calibration import calibration, expected_calibration_error
from judgecal.data import load_rows


def rows(items):
    return load_rows(
        [
            {
                "example_id": str(index),
                "human": human,
                "judge": judge,
                "confidence": confidence,
                "position": position,
            }
            for index, (human, judge, confidence, position) in enumerate(items)
        ]
    )


class CalibrationTest(unittest.TestCase):
    def test_a_bucket_holds_the_rows_inside_it(self):
        table = calibration(rows([("pass", "pass", 0.5, ""), ("pass", "pass", 0.9, "")]))
        self.assertEqual([bucket["count"] for bucket in table], [1, 0, 1, 0])

    def test_accuracy_inside_a_bucket_is_measured(self):
        table = calibration(rows([("pass", "pass", 0.9, ""), ("pass", "fail", 0.9, "")]))
        bucket = [item for item in table if item["count"]][0]
        self.assertEqual(bucket["accuracy"], 0.5)

    def test_the_gap_is_confidence_minus_accuracy(self):
        table = calibration(rows([("pass", "pass", 0.9, ""), ("pass", "fail", 0.9, "")]))
        bucket = [item for item in table if item["count"]][0]
        self.assertAlmostEqual(bucket["gap"], 0.9 - 0.5)

    def test_an_empty_bucket_reports_zero_count(self):
        table = calibration(rows([("pass", "pass", 0.9, "")]))
        self.assertEqual(table[0]["count"], 0)

    def test_a_perfectly_calibrated_judge_has_zero_error(self):
        items = [("pass", "pass", 1.0, "")] * 4 + [("pass", "fail", 0.0, "")] * 1
        self.assertLess(expected_calibration_error(rows(items)), 0.25)

    def test_an_overconfident_judge_has_a_large_error(self):
        items = [("pass", "fail", 1.0, "")] * 5
        self.assertAlmostEqual(expected_calibration_error(rows(items)), 1.0)

    def test_the_error_of_nothing_is_zero(self):
        self.assertEqual(expected_calibration_error([]), 0.0)


class BiasTest(unittest.TestCase):
    def test_no_positions_means_no_measurement(self):
        self.assertIsNone(position_bias(rows([("pass", "pass", 0.9, "")])))

    def test_a_judge_that_prefers_the_first_answer_shows_a_positive_gap(self):
        items = [("pass", "pass", 0.9, "first")] * 3 + [("pass", "fail", 0.9, "second")] * 1
        self.assertAlmostEqual(position_bias(rows(items))["gap"], 1.0)

    def test_a_neutral_judge_has_no_gap(self):
        items = [("pass", "pass", 0.9, "first")] + [("pass", "pass", 0.9, "second")]
        self.assertEqual(position_bias(rows(items))["gap"], 0.0)


if __name__ == "__main__":
    unittest.main()
