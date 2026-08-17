"""Personalized therapy agents — user profiles and session memory with database storage."""

from typing import List
import json
from database import get_db_connection
from utils.helpers import timestamp


def get_or_create_profile(user_id: str) -> dict:
    """Get user profile from database or create default."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM user_profiles WHERE user_id = ?", (user_id,))
    row = cursor.fetchone()
    
    if row:
        profile = {
            "user_id": row["user_id"],
            "preferred_agent": row["preferred_agent"],
            "preferred_domain": row["preferred_domain"],
            "session_count": row["session_count"],
            "recurring_themes": json.loads(row["recurring_themes"]),
            "created_at": row["created_at"],
        }
        conn.close()
        return profile
    
    # Create new profile
    now = timestamp()
    cursor.execute(
        """INSERT INTO user_profiles 
           (user_id, preferred_agent, preferred_domain, session_count, recurring_themes, created_at, updated_at)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (user_id, "supportive", "therapy", 0, "[]", now, now)
    )
    conn.commit()
    conn.close()
    
    return {
        "user_id": user_id,
        "preferred_agent": "supportive",
        "preferred_domain": "therapy",
        "session_count": 0,
        "recurring_themes": [],
        "created_at": now,
    }


def update_profile(user_id, agent=None, domain=None):
    """Update user preferences in database."""
    profile = get_or_create_profile(user_id)
    
    updates = []
    values = []
    
    if agent:
        updates.append("preferred_agent = ?")
        values.append(agent)
    if domain:
        updates.append("preferred_domain = ?")
        values.append(domain)
    
    if updates:
        updates.append("updated_at = ?")
        values.append(timestamp())
        values.append(user_id)
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            f"UPDATE user_profiles SET {', '.join(updates)} WHERE user_id = ?",
            values
        )
        conn.commit()
        conn.close()
    
    return get_or_create_profile(user_id)


def record_session(user_id, user_text, mood, agent):
    """Record session turn and extract recurring themes in database."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Update session count
    cursor.execute(
        "UPDATE user_profiles SET session_count = session_count + 1, updated_at = ? WHERE user_id = ?",
        (timestamp(), user_id)
    )
    
    # Record session history
    cursor.execute(
        """INSERT INTO session_history (user_id, timestamp, mood, agent, text_preview)
           VALUES (?, ?, ?, ?, ?)""",
        (user_id, timestamp(), mood, agent, user_text[:100])
    )
    
    # Get current recurring themes
    cursor.execute("SELECT recurring_themes FROM user_profiles WHERE user_id = ?", (user_id,))
    row = cursor.fetchone()
    recurring_themes = json.loads(row["recurring_themes"]) if row else []
    
    # Add new mood if not neutral and not already in themes
    if mood != "neutral" and mood not in recurring_themes:
        if len(recurring_themes) < 5:
            recurring_themes.append(mood)
            cursor.execute(
                "UPDATE user_profiles SET recurring_themes = ?, updated_at = ? WHERE user_id = ?",
                (json.dumps(recurring_themes), timestamp(), user_id)
            )
    
    conn.commit()
    conn.close()
    
    return recurring_themes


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
