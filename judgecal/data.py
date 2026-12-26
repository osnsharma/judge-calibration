"""Judge verdicts next to human labels."""

from dataclasses import dataclass

LABELS = ("pass", "fail")


@dataclass(frozen=True)
class Row:
    example_id: str
    human: str
    judge: str
    confidence: float = 1.0
    position: str = ""


def load_rows(rows):
    """rows is a list of dicts with human, judge and optional confidence and position."""
    parsed = []
    seen = set()
    for row in rows:
        example_id = str(row["example_id"])
        if example_id in seen:
            raise ValueError("example %r appears twice" % example_id)
        seen.add(example_id)
        human, judge = row["human"], row["judge"]
        for label in (human, judge):
            if label not in LABELS:
                raise ValueError("example %r has label %r, expected pass or fail" % (example_id, label))
        confidence = float(row.get("confidence", 1.0))
        if not 0.0 <= confidence <= 1.0:
            raise ValueError("example %r has confidence outside 0..1" % example_id)
        position = str(row.get("position", ""))
        if position not in ("", "first", "second"):
            raise ValueError("example %r has position %r" % (example_id, position))
        parsed.append(Row(example_id, human, judge, confidence, position))
    if not parsed:
        raise ValueError("no rows")
    return parsed
