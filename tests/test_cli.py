import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from judgecal.cli import main

ROWS = [
    {"example_id": "e1", "human": "pass", "judge": "pass", "confidence": 0.9, "position": "first"},
    {"example_id": "e2", "human": "fail", "judge": "pass", "confidence": 0.9, "position": "second"},
    {"example_id": "e3", "human": "fail", "judge": "fail", "confidence": 0.7, "position": "first"},
]


def run(argv):
    out = io.StringIO()
    with redirect_stdout(out):
        code = main(argv)
    return code, out.getvalue()


class CliTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.path = Path(self.dir.name) / "rows.json"
        self.path.write_text(json.dumps(ROWS), encoding="utf-8")

    def test_report_prints_the_matrix_and_the_numbers(self):
        code, text = run(["report", "--data", str(self.path), "--name", "trial"])
        self.assertEqual(code, 0)
        self.assertIn("trial: 3 examples", text)
        self.assertIn("Cohen's kappa", text)
        self.assertIn("expected calibration error", text)

    def test_report_names_the_position_gap(self):
        _code, text = run(["report", "--data", str(self.path)])
        self.assertIn("position: passes", text)

    def test_a_file_that_is_not_a_list_is_refused(self):
        bad = Path(self.dir.name) / "bad.json"
        bad.write_text('{"rows": []}', encoding="utf-8")
        with self.assertRaises(SystemExit):
            run(["report", "--data", str(bad)])


if __name__ == "__main__":
    unittest.main()
