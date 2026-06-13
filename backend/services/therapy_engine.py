"""
Therapy Engine — generates supportive therapeutic responses.

Design principle: responses are STATEMENTS (validation, reflection, guidance),
not interrogative Q&A. We avoid "How does that make you feel?" style outputs.
"""

MOOD_OPENINGS = {
    "sad": (
        "I hear the weight in what you're sharing, and I want you to know "
        "that feeling sad in response to what you're going through is a human "
        "and understandable reaction."
    ),
    "angry": (
        "It sounds like something has stirred real frustration in you, "
        "and that anger often signals that something important to you "
        "feels threatened or unfair."
    ),
    "anxious": (
        "I can sense the tension and worry in your words, and anxiety "
        "often shows up when your mind is trying to protect you from "
        "uncertainty or perceived danger."
    ),
    "happy": (
        "I'm glad to hear a lighter note in what you've shared — "
        "moments of relief and gratitude deserve to be acknowledged "
        "and held with care."
    ),
    "neutral": (
        "Thank you for opening up and sharing what's on your mind. "
        "Whatever you're feeling right now is valid, and you took "
        "a meaningful step by expressing it."
    ),
}

AGENT_STRATEGIES = {
    "supportive": "Emotional validation + gentle encouragement",
    "cbt": "Cognitive reframing + thought-pattern awareness",
    "mindfulness": "Grounding + present-moment awareness",
    "person_centered": "Empathic reflection + unconditional positive regard",
}

AGENT_GUIDANCE = {
    "supportive": [
        "What you're experiencing matters, and you don't have to carry it alone.",
        "Be gentle with yourself today — healing rarely follows a straight line.",
        "Small acts of self-care, even brief ones, can create a little more breathing room.",
    ],
    "cbt": [
        "Notice the thoughts that accompany this feeling — they are not facts, "
        "they are interpretations your mind is offering under stress.",
        "When a difficult thought arises, try naming it: 'I'm having the thought that…' "
        "— this small distance can soften its grip.",
        "Consider one piece of evidence that challenges the harshest interpretation "
        "you're holding right now.",
    ],
    "mindfulness": [
        "Bring attention to your breath for a few slow cycles — "
        "inhale for four counts, hold briefly, exhale for six.",
        "Notice five things you can see, four you can touch, three you can hear — "
        "this anchors you in the present moment.",
        "Allow the feeling to be here without needing to fix it immediately; "
        "awareness itself is a form of care.",
    ],
    "person_centered": [
        "You are the expert on your own experience, and what you've shared "
        "reflects real inner wisdom about what you need.",
        "There is no 'right' way to feel — your emotional truth deserves "
        "space and respect.",
        "Trust that your capacity to navigate this is already within you, "
        "even when it doesn't feel that way.",
    ],
}

DOMAIN_CONTEXT = {
    "therapy": (
        "Your emotional wellbeing is the focus here, and every feeling "
        "you've named is a signal worth listening to with compassion."
    ),
    "education": (
        "Academic pressure can touch every part of life — the stress you're "
        "describing is something many learners face, and it doesn't reflect "
        "your worth or capability."
    ),
    "law": (
        "Navigating legal or ethical dilemmas can feel isolating and heavy. "
        "While I cannot offer legal advice, I can support you in clarifying "
        "your values and emotional response to the situation."
    ),
    "decision_making": (
        "Important decisions often bring mixed emotions — that complexity "
        "is natural, not a sign that you're failing to choose 'correctly.'"
    ),
}

MOOD_CLOSINGS = {
    "sad": "You are not alone in this, and reaching out — as you've done here — is an act of courage.",
    "angry": "Your feelings are information, not a flaw. You deserve space to process them safely.",
    "anxious": "This feeling will shift. You have survived difficult moments before, and that strength is still in you.",
    "happy": "Hold onto this moment — positive feelings are worth savoring and building upon.",
    "neutral": "I'm here with you. Take things one step at a time, at your own pace.",
}


def _reflect_user_content(user_text: str) -> str:
    """Brief reflective statement based on what the user shared."""
    if not user_text or len(user_text.strip()) < 5:
        return ""

    snippet = user_text.strip()
    if len(snippet) > 120:
        snippet = snippet[:117] + "…"

    return (
        f"What you've shared — \"{snippet}\" — tells me this is something "
        f"that has been sitting with you, and it makes sense that it would "
        f"affect how you're feeling."
    )


def generate_therapy_response(
    user_text: str,
    emotional_state: dict,
    agent_id: str = "supportive",
    domain: str = "therapy",
    recurring_themes=None,
):
    """
    Generate a therapy-format response (statements, not questions).
    Returns (response_text, strategy_name).
    """
    mood = emotional_state.get("mood", "neutral")
    agent_id = agent_id if agent_id in AGENT_STRATEGIES else "supportive"
    domain = domain if domain in DOMAIN_CONTEXT else "therapy"
    strategy = AGENT_STRATEGIES[agent_id]

    parts = []

    # 1. Emotional validation opening
    parts.append(MOOD_OPENINGS.get(mood, MOOD_OPENINGS["neutral"]))

    # 2. Reflect user's own words
    reflection = _reflect_user_content(user_text)
    if reflection:
        parts.append(reflection)

    # 3. Domain-aware context
    parts.append(DOMAIN_CONTEXT[domain])

    # 4. Personalized note for returning themes
    if recurring_themes and mood in recurring_themes:
        parts.append(
            f"I notice that feelings of {mood} have come up for you before in our "
            f"conversations — patterns like this often point to something that "
            f"needs ongoing care and attention, not a quick fix."
        )

    # 5. Agent-specific therapeutic guidance (statements)
    guidance = AGENT_GUIDANCE.get(agent_id, AGENT_GUIDANCE["supportive"])
    for line in guidance:
        parts.append(line)

    # 6. Practical grounding steps
    parts.append(
        "Right now, you might gently focus on what is within your control: "
        "one slow breath, one small kind action toward yourself, "
        "and permission to pause before reacting."
    )

    # 7. Closing affirmation
    parts.append(MOOD_CLOSINGS.get(mood, MOOD_CLOSINGS["neutral"]))

    response = "\n\n".join(parts)
    return response, strategy
