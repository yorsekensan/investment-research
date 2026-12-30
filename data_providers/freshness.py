"""Small helpers for displaying source observation freshness without guessing."""
from datetime import datetime, timezone


def format_observation_age(observed_at, now=None) -> str:
    """Return an age label; never assign a stale/healthy threshold implicitly."""
    if observed_at is None:
        return "Not supplied"
    if not isinstance(observed_at, datetime):
        return "Invalid timestamp"
    if observed_at.tzinfo is None or observed_at.utcoffset() is None:
        return "Invalid timezone"
    current = now or datetime.now(timezone.utc)
    if current.tzinfo is None or current.utcoffset() is None:
        raise ValueError("now must be timezone-aware")
    age_seconds = (current.astimezone(timezone.utc) - observed_at.astimezone(timezone.utc)).total_seconds()
    if age_seconds < -300:
        return "Future timestamp"
    return f"{max(age_seconds, 0) / 3600:.1f}h ago"
