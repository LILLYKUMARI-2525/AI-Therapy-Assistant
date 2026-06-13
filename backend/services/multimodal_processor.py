"""Multimodal fusion — text, voice, facial, and physiological signals."""

from utils.helpers import clean_text, clamp

MOOD_KEYWORDS = {
    "sad": ["sad", "depressed", "down", "lonely", "grief", "crying", "empty"],
    "angry": ["angry", "frustrated", "furious", "irritated", "rage", "mad"],
    "anxious": ["anxious", "worried", "nervous", "panic", "stress", "overwhelmed", "scared"],
    "happy": ["happy", "grateful", "excited", "hopeful", "relieved", "calm"],
}

FACIAL_MOOD_MAP = {
    "happy": "happy",
    "sad": "sad",
    "angry": "angry",
    "fear": "anxious",
    "surprise": "neutral",
    "disgust": "angry",
    "neutral": "neutral",
}

VOICE_TONE_MAP = {
    "calm": ("neutral", 0.1),
    "trembling": ("anxious", 0.25),
    "flat": ("sad", 0.2),
    "loud": ("angry", 0.2),
    "hesitant": ("anxious", 0.15),
}


def _detect_mood_from_text(text):
    """Keyword-based mood detection from text."""
    if not text:
        return "neutral", 0.5

    lowered = text.lower()
    scores = {mood: 0 for mood in MOOD_KEYWORDS}

    for mood, keywords in MOOD_KEYWORDS.items():
        for kw in keywords:
            if kw in lowered:
                scores[mood] += 1

    best = max(scores, key=scores.get)
    if scores[best] == 0:
        return "neutral", 0.55

    total = sum(scores.values())
    confidence = clamp(0.5 + (scores[best] / max(total, 1)) * 0.4)
    return best, confidence


def _fuse_modalities(text_mood, text_conf, voice, facial, physio) -> dict:
    """Weighted fusion of all modality signals."""
    mood_weights = {text_mood: text_conf * 0.45}

    if voice:
        tone = voice.get("tone", "calm")
        v_mood, v_weight = VOICE_TONE_MAP.get(tone, ("neutral", 0.1))
        mood_weights[v_mood] = mood_weights.get(v_mood, 0) + v_weight

    if facial:
        expression = facial.get("expression", "neutral")
        f_mood = FACIAL_MOOD_MAP.get(expression, "neutral")
        f_conf = facial.get("confidence", 0.6)
        mood_weights[f_mood] = mood_weights.get(f_mood, 0) + f_conf * 0.25

    if physio:
        hr = physio.get("heart_rate", 72)
        stress = physio.get("stress_level", 0.3)
        if stress > 0.7 or hr > 100:
            mood_weights["anxious"] = mood_weights.get("anxious", 0) + stress * 0.3
        elif stress < 0.2 and hr < 65:
            mood_weights["happy"] = mood_weights.get("happy", 0) + 0.1

    if not mood_weights:
        return {"mood": "neutral", "confidence": 0.5}

    final_mood = max(mood_weights, key=mood_weights.get)
    total_weight = sum(mood_weights.values())
    confidence = clamp(mood_weights[final_mood] / max(total_weight, 0.01))

    modalities_used = ["text"]
    if voice:
        modalities_used.append("voice")
    if facial:
        modalities_used.append("facial")
    if physio:
        modalities_used.append("physiological")

    return {
        "mood": final_mood,
        "confidence": round(confidence, 2),
        "modalities_used": modalities_used,
        "fusion_weights": {k: round(v, 2) for k, v in mood_weights.items()},
    }


def analyze_multimodal_input(text, voice=None, facial=None, physio=None) -> dict:
    """
    Analyze and fuse multimodal emotional signals.
    Replace keyword logic with ML models (CNN/RNN) when ready.
    """
    text = clean_text(text or "")
    text_mood, text_conf = _detect_mood_from_text(text)
    result = _fuse_modalities(text_mood, text_conf, voice, facial, physio)
    result["text_snippet"] = text[:80] if text else ""
    return result
