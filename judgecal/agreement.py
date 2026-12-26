"""Agreement, and the chance correction that makes it mean something.

Raw agreement flatters any judge whose verdicts are lopsided. A judge that says
"pass" every time agrees with a human set that passes 62% of the time on 62% of
examples, which sounds respectable until you notice it has learned nothing.
Cohen's kappa subtracts exactly that: what the two would agree on by chance
given how often each says each label.
"""

from dataclasses import dataclass

from .data import LABELS


@dataclass(frozen=True)
class Confusion:
    counts: dict
    total: int

    def get(self, human, judge):
        return self.counts.get((human, judge), 0)

    @property
    def agreement(self):
        return (self.get("pass", "pass") + self.get("fail", "fail")) / self.total

    @property
    def judge_pass_rate(self):
        return (self.get("pass", "pass") + self.get("fail", "pass")) / self.total

    @property
    def human_pass_rate(self):
        return (self.get("pass", "pass") + self.get("pass", "fail")) / self.total

    def describe(self):
        lines = ["%-10s %8s %8s" % ("human \\ judge", "pass", "fail")]
        for human in LABELS:
            lines.append(
                "%-10s %8d %8d" % (human, self.get(human, "pass"), self.get(human, "fail"))
            )
        return "\n".join(lines)


def confusion(rows):
    counts = {}
    for row in rows:
        key = (row.human, row.judge)
        counts[key] = counts.get(key, 0) + 1
    return Confusion(counts, len(rows))


def agreement(rows):
    return confusion(rows).agreement


def cohens_kappa(rows):
    """(observed - expected) / (1 - expected), with expected from the marginals."""
    matrix = confusion(rows)
    expected = matrix.judge_pass_rate * matrix.human_pass_rate + (
        (1 - matrix.judge_pass_rate) * (1 - matrix.human_pass_rate)
    )
    if expected >= 1.0:
        return 1.0 if matrix.agreement >= 1.0 else 0.0
    return (matrix.agreement - expected) / (1 - expected)
