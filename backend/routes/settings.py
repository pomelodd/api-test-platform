from flask import Blueprint, request, jsonify
from services import llm_service

bp = Blueprint("settings", __name__, url_prefix="/api/settings")


@bp.get("")
def get_settings():
    s = llm_service.load_settings()
    # Mask API key
    masked = dict(s)
    if masked.get("api_key"):
        key = masked["api_key"]
        masked["api_key"] = key[:8] + "****" + key[-4:] if len(key) > 12 else "****"
    return jsonify(masked)


@bp.post("")
def save_settings():
    data = request.get_json(force=True)
    # Only update known fields
    allowed = {"api_key", "base_url", "model"}
    filtered = {k: v for k, v in data.items() if k in allowed}
    # Don't overwrite key if sending masked value
    if "api_key" in filtered and "****" in filtered["api_key"]:
        del filtered["api_key"]
    result = llm_service.save_settings(filtered)
    return jsonify({"ok": True, "model": result.get("model"), "base_url": result.get("base_url")})


@bp.post("/test-connection")
def test_connection():
    ok, result = llm_service.test_connection()
    return jsonify({"ok": ok, "result": result})
