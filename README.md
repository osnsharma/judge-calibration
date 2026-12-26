# judge-calibration

Measure an LLM judge against human labels: agreement that accounts for chance, calibration by confidence, and position bias.

```
$ python3 demo.py
40 examples each, the same human labels

judge                   agreement    kappa    ECE position gap
judge_lazy                  0.600    0.000  0.300         +0 pts
judge_calibrated            0.900    0.796  0.091        -10 pts
judge_overconfident         0.775    0.536  0.215        -15 pts

kappa is the column to read: the judge that always passes agrees 60% of the
time and has learned nothing, which is exactly what a kappa of zero says.

========================================================================
judge_lazy (always passes): 40 examples

human \ judge     pass     fail
pass             24        0
fail             16        0

raw agreement 0.600, Cohen's kappa 0.000
judge passes 100%, humans pass 60%

confidence      count mean stated  accuracy     gap
0.80 - 0.95       40       0.90      0.60   +0.30
expected calibration error 0.300
position: passes 100% first, 100% second (gap +0 points)

========================================================================
judge_overconfident (confident, often wrong): 40 examples

human \ judge     pass     fail
pass             19        5
fail              4       12

raw agreement 0.775, Cohen's kappa 0.536
judge passes 57%, humans pass 60%

confidence      count mean stated  accuracy     gap
0.95 - 1.01       40       0.99      0.78   +0.21
expected calibration error 0.215
position: passes 50% first, 65% second (gap -15 points)

the confident judge is right 78% of the time and says 99%. One bucket, one
gap, and no way to route around the cases it gets wrong: a judge that
spreads its confidence is a judge whose confident verdicts can be trusted.
```

No dependencies, no API key. Python 3.9 or newer, standard library only.

## Why raw agreement is the wrong number

Three judges, forty examples, the same human labels:

| judge | raw agreement | Cohen's kappa | ECE |
| --- | --- | --- | --- |
| always passes | 0.600 | 0.000 | 0.300 |
| careful | 0.900 | 0.796 | 0.091 |
| confident, often wrong | 0.775 | 0.536 | 0.215 |

The first judge says "pass" on every example and agrees with the humans 60% of the time. On raw agreement that looks like a working judge. Kappa subtracts what the two would agree on by chance given how often each uses each label, and it lands on exactly zero: the judge has learned nothing.

The third judge is the one that gets shipped by accident. It agrees 78% of the time, which beats most honest judges on a hard set, and it says it is 99% sure on every single row. Its calibration error is 0.215 and every one of its verdicts claims a certainty it does not have.

## What the report contains

- **The confusion matrix** with human labels down the side and judge verdicts across the top, plus both pass rates, so a lopsided judge is visible before any score is read.
- **Raw agreement and Cohen's kappa.** Both, because the gap between them is the finding.
- **A calibration table**: rows bucketed by stated confidence, with mean confidence, measured accuracy and the gap between them. A judge whose confident bucket is accurate can be routed: trust it there, review the rest. A judge with one bucket cannot be routed at all.
- **Expected calibration error**, the count-weighted mean of those gaps.
- **Position bias**, the difference in pass rate between answers shown first and second. It reports `None` rather than zero when the data records no position, because not measured is not the same as measured as neutral.

## Command line

```
$ python3 -m judgecal report --data data/judge_overconfident.json --name "confident judge"
confident judge: 40 examples

human \ judge     pass     fail
pass             19        5
fail              4       12

raw agreement 0.775, Cohen's kappa 0.536
judge passes 57%, humans pass 60%

confidence      count mean stated  accuracy     gap
0.95 - 1.01       40       0.99      0.78   +0.21
expected calibration error 0.215
position: passes 50% first, 65% second (gap -15 points)
```

Input is a JSON list of `{"example_id": ..., "human": "pass"|"fail", "judge": "pass"|"fail", "confidence": 0..1, "position": "first"|"second"}`. `confidence` defaults to 1.0 and `position` may be omitted.

## Layout

```
judgecal/data.py         parsing and validating verdict rows
judgecal/agreement.py    the confusion matrix, raw agreement, Cohen's kappa
judgecal/calibration.py  confidence buckets and expected calibration error
judgecal/bias.py         position bias
judgecal/report.py       one page per judge
judgecal/cli.py          report
data/judge_lazy.json     a judge that always passes
data/judge_calibrated.json      a careful judge
data/judge_overconfident.json   a judge that is sure of everything
demo.py                  the run printed above
```

## Tests

```
$ python3 -m unittest discover -s tests -p 'test_*.py'
Ran 29 tests in 0.003s

OK
```

29 tests: row validation, the confusion matrix and both pass rates, kappa at perfect agreement, at chance and below chance, bucket membership and the confidence-accuracy gap, the calibration error of a perfectly calibrated judge and of an overconfident one, position bias including the not-measured case, and the CLI.

## What it does not do

- Binary pass and fail only. A graded rubric needs weighted kappa, which is a different formula and not implemented here.
- No significance test on kappa. With forty examples the interval around it is wide, and `eval-bootstrap-compare` in the same series is the tool for that question.
- Position bias needs the same examples judged in both positions to be meaningful; this reports the gap in pass rate, not a paired comparison.
- One judge at a time. Comparing two judges to each other, rather than to humans, is a different matrix.
