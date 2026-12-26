import unittest

from judgecal.agreement import agreement, cohens_kappa, confusion
from judgecal.data import load_rows


def rows(pairs, **extra):
    return load_rows(
        [dict({"example_id": str(index), "human": human, "judge": judge}, **extra) for index, (human, judge) in enumerate(pairs)]
    )


class ConfusionTest(unittest.TestCase):
    def test_counts_land_in_the_right_cells(self):
        matrix = confusion(rows([("pass", "pass"), ("pass", "fail"), ("fail", "pass"), ("fail", "fail")]))
        self.assertEqual(matrix.get("pass", "pass"), 1)
        self.assertEqual(matrix.get("fail", "pass"), 1)
        self.assertEqual(matrix.total, 4)

    def test_raw_agreement_is_the_diagonal(self):
        self.assertEqual(agreement(rows([("pass", "pass"), ("pass", "fail")])), 0.5)

    def test_the_judge_pass_rate(self):
        matrix = confusion(rows([("pass", "pass"), ("fail", "pass"), ("fail", "fail")]))
        self.assertAlmostEqual(matrix.judge_pass_rate, 2 / 3)

    def test_the_human_pass_rate(self):
        matrix = confusion(rows([("pass", "pass"), ("fail", "pass"), ("fail", "fail")]))
        self.assertAlmostEqual(matrix.human_pass_rate, 1 / 3)

    def test_the_matrix_prints_its_labels(self):
        self.assertIn("human", confusion(rows([("pass", "pass")])).describe())


class KappaTest(unittest.TestCase):
    def test_perfect_agreement_scores_one(self):
        self.assertAlmostEqual(cohens_kappa(rows([("pass", "pass"), ("fail", "fail")])), 1.0)

    def test_a_judge_that_always_passes_scores_zero(self):
        pairs = [("pass", "pass")] * 6 + [("fail", "pass")] * 4
        self.assertAlmostEqual(cohens_kappa(rows(pairs)), 0.0)

    def test_kappa_is_below_raw_agreement_when_the_labels_are_lopsided(self):
        pairs = [("pass", "pass")] * 9 + [("fail", "pass")] * 1
        self.assertLess(cohens_kappa(rows(pairs)), agreement(rows(pairs)))

    def test_a_worse_than_chance_judge_scores_negative(self):
        pairs = [("pass", "fail")] * 9 + [("fail", "pass")] * 1
        self.assertLess(cohens_kappa(rows(pairs)), 0.0)


if __name__ == "__main__":
    unittest.main()
