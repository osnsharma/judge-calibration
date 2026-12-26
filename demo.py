"""Compare three judges that look similar by raw agreement and are not."""

import json
from pathlib import Path

from judgecal.data import load_rows
from judgecal.report import report

JUDGES = (
    ("judge_lazy", "always passes"),
    ("judge_calibrated", "careful"),
    ("judge_overconfident", "confident, often wrong"),
)

print("40 examples each, the same human labels\n")
print("%-22s %10s %8s %6s %10s" % ("judge", "agreement", "kappa", "ECE", "position gap"))
reports = []
for key, label in JUDGES:
    rows = load_rows(json.loads(Path("data/%s.json" % key).read_text(encoding="utf-8")))
    result = report("%s (%s)" % (key, label), rows)
    reports.append(result)
    print(
        "%-22s %10.3f %8.3f %6.3f %+10.0f pts"
        % (key, result.agreement, result.kappa, result.ece, 100 * result.bias["gap"])
    )

print("\nkappa is the column to read: the judge that always passes agrees 60% of the")
print("time and has learned nothing, which is exactly what a kappa of zero says.\n")

print("=" * 72)
print(reports[0].describe())
print("\n" + "=" * 72)
print(reports[2].describe())
print("\nthe confident judge is right 78% of the time and says 99%. One bucket, one")
print("gap, and no way to route around the cases it gets wrong: a judge that")
print("spreads its confidence is a judge whose confident verdicts can be trusted.")
