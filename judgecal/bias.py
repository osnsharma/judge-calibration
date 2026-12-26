"""Position bias: does the judge prefer whichever answer it saw first?

Only rows that record a position count. The number to look at is the gap in pass
rate between the two positions, not the pass rate itself: a judge that passes
more of everything is not necessarily biased by position.
"""

from .agreement import confusion


def position_bias(rows):
    first = [row for row in rows if row.position == "first"]
    second = [row for row in rows if row.position == "second"]
    if not first or not second:
        return None
    first_rate = confusion(first).judge_pass_rate
    second_rate = confusion(second).judge_pass_rate
    return {
        "first_count": len(first),
        "second_count": len(second),
        "first_pass_rate": first_rate,
        "second_pass_rate": second_rate,
        "gap": first_rate - second_rate,
    }
