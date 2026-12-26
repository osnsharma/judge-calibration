import unittest

from judgecal.data import load_rows


def row(**overrides):
    base = {"example_id": "e1", "human": "pass", "judge": "pass"}
    base.update(overrides)
    return base


class LoadTest(unittest.TestCase):
    def test_a_row_is_parsed(self):
        self.assertEqual(load_rows([row()])[0].judge, "pass")

    def test_confidence_defaults_to_certain(self):
        self.assertEqual(load_rows([row()])[0].confidence, 1.0)

    def test_a_duplicate_example_is_refused(self):
        with self.assertRaises(ValueError):
            load_rows([row(), row()])

    def test_an_unknown_label_is_refused(self):
        with self.assertRaises(ValueError):
            load_rows([row(judge="maybe")])

    def test_a_confidence_outside_zero_to_one_is_refused(self):
        with self.assertRaises(ValueError):
            load_rows([row(confidence=1.5)])

    def test_an_unknown_position_is_refused(self):
        with self.assertRaises(ValueError):
            load_rows([row(position="third")])

    def test_no_rows_is_refused(self):
        with self.assertRaises(ValueError):
            load_rows([])


if __name__ == "__main__":
    unittest.main()
