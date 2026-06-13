"""Explainability layer — transparent AI reasoning output."""

from typing import List, Optional

from config import THERAPY_AGENTS, DOMAINS


def explain_decision(
    emotional_state: dict,
    strategy: str,
    agent_id: str,
    domain: str,
    safety_result: dict,
    personalization_notes: Optional[List[str]] = None,
) -> dict:
    """Build a structured explainability payload for the frontend."""
    agent = THERAPY_AGENTS.get(agent_id, {})
    domain_desc = DOMAINS.get(domain, DOMAINS["therapy"])

    return {
        "emotion_analysis": {
            "detected_mood": emotional_state.get("mood", "neutral"),
            "confidence": emotional_state.get("confidence", 0.0),
            "modalities_used": emotional_state.get("modalities_used", ["text"]),
            "fusion_weights": emotional_state.get("fusion_weights", {}),
        },
        "therapy_method": {
            "strategy": strategy,
            "agent": agent.get("name", agent_id),
            "agent_description": agent.get("description", ""),
        },
        "domain_context": {
            "domain": domain,
            "description": domain_desc,
        },
        "safety_assessment": {
            "risk_level": safety_result.get("risk_level", "none"),
            "passed": safety_result.get("safe", True),
            "trigger": safety_result.get("trigger"),
        },
        "personalization": personalization_notes or [],
        "reason": (
            f"Detected {emotional_state.get('mood', 'neutral')} emotional pattern "
            f"via {', '.join(emotional_state.get('modalities_used', ['text']))}. "
            f"Applied {strategy} through the {agent.get('name', agent_id)} agent "
            f"in {domain} mode. Response uses therapeutic statements "
            f"(validation + guidance) rather than interrogative questioning."
        ),
    }
