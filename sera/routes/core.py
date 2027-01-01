"""Core blueprint: health + usage endpoints (URLs unchanged)."""
import os
from flask import Blueprint, current_app, jsonify
from sera.config import gemini_model

core_bp = Blueprint("core", __name__)

@core_bp.route("/api/health")
def health():
    key = bool(os.environ.get("GEMINI_API_KEY"))
    return jsonify({"status": "ok", "app": "SERA AI Assistant", "version": "4.7",
                    "gemini": key, "gemini_model": gemini_model() if key else None,
                    "gemini_error": (current_app.config.get("SERA_GEMINI_ERROR") or (lambda: None))()})

@core_bp.route("/api/usage")
def usage():
    key = bool(os.environ.get("GEMINI_API_KEY"))
    counter = current_app.config.get("SERA_USAGE", {"chats": 0})
    return jsonify({"chats_served": counter.get("chats", 0), "plan": "free",
                    "llm": "gemini" if key else "free-fallback",
                    "gemini_model": gemini_model() if key else None})
