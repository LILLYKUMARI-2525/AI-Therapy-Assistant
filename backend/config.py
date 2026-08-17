"""Application configuration."""

import os
from pathlib import Path

DEBUG = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
HOST = os.environ.get("HOST", "0.0.0.0")
PORT = int(os.environ.get("PORT", "5000"))

# Database path for persistent storage
BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = os.environ.get("DATABASE_PATH", str(BASE_DIR / "therapy_assistant.db"))

# Comma-separated origins for CORS (e.g. https://myapp.onrender.com)
ALLOWED_ORIGINS = os.environ.get(
    "ALLOWED_ORIGINS",
    "http://127.0.0.1:5000,http://localhost:5000",
).split(",")

# Therapy agent styles
THERAPY_AGENTS = {
    "supportive": {
        "name": "Supportive Companion",
        "description": "Warm validation and gentle encouragement",
    },
    "cbt": {
        "name": "CBT Guide",
        "description": "Cognitive reframing and thought patterns",
    },
    "mindfulness": {
        "name": "Mindfulness Coach",
        "description": "Grounding, breath, and present-moment awareness",
    },
    "person_centered": {
        "name": "Person-Centered Listener",
        "description": "Empathic reflection without judgment",
    },
}

# Expansion domains (therapy-first, domain-aware tone)
DOMAINS = {
    "therapy": "General emotional support and mental wellness",
    "education": "Academic stress, learning anxiety, study balance",
    "law": "Ethical decision support (not legal advice)",
    "decision_making": "Structured reflection for life choices",
}

# Crisis resources shown when safety layer triggers
CRISIS_RESOURCES = [
    "National Suicide Prevention Lifeline: 988 (US)",
    "Crisis Text Line: Text HOME to 741741",
    "International Association for Suicide Prevention: https://www.iasp.info/resources/Crisis_Centres/",
]
