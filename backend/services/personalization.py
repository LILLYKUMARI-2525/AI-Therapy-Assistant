"""Personalized therapy agents — user profiles and session memory."""

from typing import List

from utils.helpers import timestamp

# In-memory store (replace with database in production)
_user_profiles: dict[str, dict] = {}
_session_history: dict[str, list] = {}


def get_or_create_profile(user_id: str) -> dict:
    """Get user profile or create default."""
    if user_id not in _user_profiles:
        _user_profiles[user_id] = {
            "user_id": user_id,
            "preferred_agent": "supportive",
            "preferred_domain": "therapy",
            "session_count": 0,
            "recurring_themes": [],
            "created_at": timestamp(),
        }
    return _user_profiles[user_id]


def update_profile(user_id, agent=None, domain=None):
    """Update user preferences."""
    profile = get_or_create_profile(user_id)
    if agent:
        profile["preferred_agent"] = agent
    if domain:
        profile["preferred_domain"] = domain
    return profile


def record_session(user_id, user_text, mood, agent):
    """Record session turn and extract recurring themes."""
    profile = get_or_create_profile(user_id)
    profile["session_count"] += 1

    if user_id not in _session_history:
        _session_history[user_id] = []

    entry = {
        "timestamp": timestamp(),
        "mood": mood,
        "agent": agent,
        "text_preview": user_text[:100],
    }
    _session_history[user_id].append(entry)

    if mood != "neutral" and mood not in profile["recurring_themes"]:
        if len(profile["recurring_themes"]) < 5:
            profile["recurring_themes"].append(mood)

    return profile["recurring_themes"]


def get_personalization_notes(user_id, mood):
    """Notes used by explainability and response tailoring."""
    profile = get_or_create_profile(user_id)
    notes = []

    if profile["session_count"] > 1:
        notes.append(f"Returning user — session #{profile['session_count']}")

    if mood in profile.get("recurring_themes", []):
        notes.append(f"Recurring emotional theme detected: {mood}")

    notes.append(f"Active agent: {profile['preferred_agent']}")
    return notes
