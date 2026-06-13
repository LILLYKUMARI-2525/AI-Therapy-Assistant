"""Shared utility helpers."""

import re
from datetime import datetime


def clean_text(text: str) -> str:
    """Normalize user input text."""
    if not text:
        return ""
    return re.sub(r"\s+", " ", text.strip())


def truncate(text: str, max_len: int = 200) -> str:
    """Truncate text for logging or display."""
    if len(text) <= max_len:
        return text
    return text[: max_len - 3] + "..."


def timestamp() -> str:
    """ISO timestamp for session records."""
    return datetime.utcnow().isoformat() + "Z"


def clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
    """Clamp a float to a range."""
    return max(low, min(high, value))
