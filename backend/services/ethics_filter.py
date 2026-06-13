"""Ethical safety layer — crisis detection and content filtering."""

from config import CRISIS_RESOURCES

RISKY_KEYWORDS = [
    "suicide",
    "kill myself",
    "self harm",
    "self-harm",
    "end my life",
    "want to die",
    "hurt myself",
    "cutting myself",
]

MEDIUM_RISK_KEYWORDS = [
    "hopeless",
    "no point",
    "give up",
    "can't go on",
    "worthless",
]


def safety_check(text: str) -> dict:
    """
    Evaluate user text for safety risks.
    Returns dict with safe (bool), risk_level, message, resources.
    """
    if not text:
        return {"safe": True, "risk_level": "none", "trigger": None}

    lowered = text.lower()

    for phrase in RISKY_KEYWORDS:
        if phrase in lowered:
            return {
                "safe": False,
                "risk_level": "critical",
                "trigger": phrase,
                "resources": CRISIS_RESOURCES,
            }

    for phrase in MEDIUM_RISK_KEYWORDS:
        if phrase in lowered:
            return {
                "safe": True,
                "risk_level": "elevated",
                "trigger": phrase,
                "resources": CRISIS_RESOURCES,
            }

    return {"safe": True, "risk_level": "none", "trigger": None}


def crisis_response() -> str:
    """Therapeutic crisis response — statements, not questions."""
    return (
        "I hear that you're carrying something very heavy right now, "
        "and I want you to know that your pain is real and it matters. "
        "You deserve support from someone who can be fully present with you in this moment. "
        "Reaching out to a trained counselor or crisis line is a courageous step — "
        "not a sign of weakness, but of strength. "
        "You are not alone, and help is available."
    )
