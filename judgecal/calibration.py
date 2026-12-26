"""Accuracy inside confidence buckets, and the number that summarises them.

A judge that is right 90% of the time and says so is more useful than one that
is right 90% of the time and is certain on every row, because the first can be
routed: trust the confident verdicts, review the rest.
"""

from .agreement import confusion

BUCKETS = ((0.0, 0.6), (0.6, 0.8), (0.8, 0.95), (0.95, 1.01))


def calibration(rows):
    """One row per confidence bucket: count, mean confidence, accuracy."""
    out = []
    for low, high in BUCKETS:
        inside = [row for row in rows if low <= row.confidence < high]
        if not inside:
            out.append({"low": low, "high": high, "count": 0, "confidence": 0.0, "accuracy": 0.0, "gap": 0.0})
            continue
        mean_confidence = sum(row.confidence for row in inside) / len(inside)
        accuracy = confusion(inside).agreement
        out.append(
            {
                "low": low,
                "high": high,
                "count": len(inside),
                "confidence": mean_confidence,
                "accuracy": accuracy,
                "gap": mean_confidence - accuracy,
            }
        )
    return out


def expected_calibration_error(rows):
    """The count-weighted average of |confidence - accuracy| across the buckets."""
    table = calibration(rows)
    total = sum(bucket["count"] for bucket in table)
    if not total:
        return 0.0
    return sum(bucket["count"] * abs(bucket["gap"]) for bucket in table) / total
