"""Small shared helpers."""

from datetime import datetime, timezone


def utcnow() -> datetime:
    """Naive UTC timestamp for storage in SQLite DateTime columns."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


def percentage(correct: int | float, total: int) -> float:
    """Score percentage (correct / total * 100), rounded to 2 decimals."""
    return round(correct / total * 100, 2) if total else 0.0
