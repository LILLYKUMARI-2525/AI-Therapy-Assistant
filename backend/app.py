import os
from pathlib import Path

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

from config import THERAPY_AGENTS, DOMAINS, HOST, PORT, DEBUG, ALLOWED_ORIGINS
from services.therapy_engine import generate_therapy_response
from services.multimodal_processor import analyze_multimodal_input
from services.ethics_filter import safety_check, crisis_response
from services.explainability import explain_decision
from services.personalization import (
    get_or_create_profile,
    update_profile,
    record_session,
    get_personalization_notes,
)
from services.audio_processor import transcribe_audio_file

BASE_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = BASE_DIR.parent / "frontend"
MAX_AUDIO_SIZE = 16 * 1024 * 1024


def get_frontend_dir():
    """Resolve frontend folder for local dev and cloud deployment."""
    if (FRONTEND_DIR / "index.html").exists():
        return FRONTEND_DIR
    static_dir = BASE_DIR / "static"
    if (static_dir / "index.html").exists():
        return static_dir
    return FRONTEND_DIR


app = Flask(__name__, static_folder=None)
app.config["MAX_CONTENT_LENGTH"] = MAX_AUDIO_SIZE
CORS(app, origins=[o.strip() for o in ALLOWED_ORIGINS if o.strip()])


@app.errorhandler(404)
def not_found(error):
    if request.path.startswith("/api/"):
        return jsonify({"error": "API endpoint not found. Restart the server."}), 404
    return jsonify({"error": "Not found"}), 404


@app.errorhandler(413)
def too_large(error):
    return jsonify({"error": "Audio file too large. Maximum size is 16 MB."}), 413


@app.errorhandler(500)
def server_error(error):
    if request.path.startswith("/api/"):
        return jsonify({"error": "Internal server error. Check server logs."}), 500
    return jsonify({"error": "Internal server error"}), 500


def _process_chat(user_text, voice, facial, physio, user_id, agent_id, domain):
    """Shared chat pipeline for text and audio inputs."""
    profile = get_or_create_profile(user_id)
    agent_id = agent_id or profile.get("preferred_agent", "supportive")
    domain = domain or profile.get("preferred_domain", "therapy")

    update_profile(user_id, agent=agent_id, domain=domain)

    emotional_state = analyze_multimodal_input(user_text, voice, facial, physio)
    safety_result = safety_check(user_text)

    if not safety_result["safe"]:
        explainability = explain_decision(
            emotional_state,
            "Crisis intervention — safety-first protocol",
            agent_id,
            domain,
            safety_result,
            ["Content blocked by ethical safety layer"],
        )
        return {
            "response": crisis_response(),
            "explainability": explainability,
            "emotion_state": emotional_state,
            "safety": safety_result,
            "resources": safety_result.get("resources", []),
            "agent": agent_id,
            "domain": domain,
        }

    recurring_themes = record_session(
        user_id, user_text, emotional_state.get("mood", "neutral"), agent_id
    )
    personalization_notes = get_personalization_notes(
        user_id, emotional_state.get("mood", "neutral")
    )

    response, strategy = generate_therapy_response(
        user_text,
        emotional_state,
        agent_id=agent_id,
        domain=domain,
        recurring_themes=recurring_themes,
    )

    if safety_result.get("risk_level") == "elevated":
        response = (
            "I want to acknowledge that what you're expressing sounds deeply painful, "
            "and you deserve real human support alongside this conversation.\n\n"
            + response
        )
        personalization_notes.append("Elevated distress signals detected in text")

    explainability = explain_decision(
        emotional_state,
        strategy,
        agent_id,
        domain,
        safety_result,
        personalization_notes,
    )

    return {
        "response": response,
        "explainability": explainability,
        "emotion_state": emotional_state,
        "safety": safety_result,
        "agent": agent_id,
        "domain": domain,
    }


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "status": "ok",
        "service": "AI Therapy Assistant",
        "environment": "production" if not DEBUG else "development",
    })


@app.route("/api/config", methods=["GET"])
def get_config():
    """Return available agents and domains for the frontend."""
    return jsonify({
        "agents": THERAPY_AGENTS,
        "domains": DOMAINS,
    })


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.json or {}
    result = _process_chat(
        user_text=data.get("text", ""),
        voice=data.get("voice"),
        facial=data.get("facial"),
        physio=data.get("physio"),
        user_id=data.get("user_id", "default_user"),
        agent_id=data.get("agent"),
        domain=data.get("domain"),
    )
    return jsonify(result)


@app.route("/api/upload-audio", methods=["POST"])
def upload_audio():
    """Transcribe uploaded audio question to text."""
    if "audio" not in request.files:
        return jsonify({"error": "No audio file. Use form field name 'audio'."}), 400

    try:
        result = transcribe_audio_file(request.files["audio"])
        return jsonify(result)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception as exc:
        return jsonify({"error": f"Audio processing failed: {exc}"}), 500


@app.route("/api/chat-audio", methods=["POST"])
def chat_audio():
    """Upload audio, transcribe it, and return therapy response in one step."""
    if "audio" not in request.files:
        return jsonify({"error": "No audio file. Use form field name 'audio'."}), 400

    try:
        transcription = transcribe_audio_file(request.files["audio"])
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception as exc:
        return jsonify({"error": f"Audio processing failed: {exc}"}), 500

    voice = {"tone": transcription.get("voice_tone", "hesitant")}
    if request.form.get("voice_tone"):
        voice = {"tone": request.form.get("voice_tone")}

    facial = None
    if request.form.get("facial_expression"):
        facial = {
            "expression": request.form.get("facial_expression"),
            "confidence": 0.75,
        }

    physio = None
    if request.form.get("heart_rate") or request.form.get("stress_level"):
        physio = {
            "heart_rate": int(request.form.get("heart_rate", 72)),
            "stress_level": float(request.form.get("stress_level", 0.3)),
        }

    result = _process_chat(
        user_text=transcription["text"],
        voice=voice,
        facial=facial,
        physio=physio,
        user_id=request.form.get("user_id", "default_user"),
        agent_id=request.form.get("agent"),
        domain=request.form.get("domain"),
    )
    result["transcription"] = transcription
    return jsonify(result)


@app.route("/")
def serve_index():
    frontend = get_frontend_dir()
    if (frontend / "index.html").exists():
        return send_from_directory(frontend, "index.html")
    return jsonify({"message": "AI Therapy Assistant API", "docs": "/api/health"}), 200


@app.route("/<path:filename>")
def serve_frontend(filename):
    """Serve CSS, JS, and assets when deployed as a single app."""
    if filename.startswith("api/"):
        return jsonify({"error": "Not found"}), 404

    frontend = get_frontend_dir()
    file_path = frontend / filename
    if file_path.is_file():
        return send_from_directory(frontend, filename)
    return jsonify({"error": "Not found"}), 404


if __name__ == "__main__":
    app.run(debug=DEBUG, host=HOST, port=PORT)
