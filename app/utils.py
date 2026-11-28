"""Small shared helpers."""

from datetime import datetime, timezone


def utcnow() -> datetime:
    """Naive UTC timestamp for storage in SQLite DateTime columns."""
    return datetime.now(timezone.utc).replace(tzinfo=None)
