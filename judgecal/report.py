"""One page per judge: the matrix, kappa, the calibration table, position bias."""

from dataclasses import dataclass

from .agreement import agreement, cohens_kappa, confusion
from .bias import position_bias
from .calibration import calibration, expected_calibration_error


@dataclass(frozen=True)
class Report:
    name: str
    rows: int
    matrix: object
    agreement: float
    kappa: float
    ece: float
    buckets: tuple
    bias: dict

    def describe(self):
        lines = ["%s: %d examples" % (self.name, self.rows), ""]
        lines.append(self.matrix.describe())
        lines.append("")
        lines.append("raw agreement %.3f, Cohen's kappa %.3f" % (self.agreement, self.kappa))
        lines.append("judge passes %.0f%%, humans pass %.0f%%" % (100 * self.matrix.judge_pass_rate, 100 * self.matrix.human_pass_rate))
        lines.append("")
        lines.append("%-14s %6s %11s %9s %7s" % ("confidence", "count", "mean stated", "accuracy", "gap"))
        for bucket in self.buckets:
            if not bucket["count"]:
                continue
            lines.append(
                "%.2f - %.2f   %6d %10.2f %9.2f %+7.2f"
                % (bucket["low"], bucket["high"], bucket["count"], bucket["confidence"], bucket["accuracy"], bucket["gap"])
            )
        lines.append("expected calibration error %.3f" % self.ece)
        if self.bias:
            lines.append(
                "position: passes %.0f%% first, %.0f%% second (gap %+.0f points)"
                % (100 * self.bias["first_pass_rate"], 100 * self.bias["second_pass_rate"], 100 * self.bias["gap"])
            )
        else:
            lines.append("position: not recorded in this data")
        return "\n".join(lines)


def report(name, rows):
    return Report(
        name=name,
        rows=len(rows),
        matrix=confusion(rows),
        agreement=agreement(rows),
        kappa=cohens_kappa(rows),
        ece=expected_calibration_error(rows),
        buckets=tuple(calibration(rows)),
        bias=position_bias(rows),
    )
