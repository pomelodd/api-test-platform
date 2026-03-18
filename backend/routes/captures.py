from flask import Blueprint, request, jsonify
from models.api_capture import list_captures, insert_captures, clear_captures
from services.normalizer import normalize_captures

bp = Blueprint("captures", __name__, url_prefix="/api/captures")


@bp.get("")
def get_captures():
    page = int(request.args.get("page", 1))
    per_page = int(request.args.get("per_page", 50))
    show_filtered = request.args.get("show_filtered", "false").lower() == "true"
    items, total = list_captures(page, per_page, show_filtered)
    return jsonify({"items": items, "total": total, "page": page, "per_page": per_page})


@bp.post("/import")
def import_captures():
    data = request.get_json(force=True)
    if not isinstance(data, list):
        return jsonify({"error": "Expected a JSON array"}), 400
    count = insert_captures(data)
    return jsonify({"inserted": count})


@bp.post("/normalize")
def run_normalize():
    stats = normalize_captures()
    return jsonify(stats)


@bp.delete("/clear")
def clear_all():
    clear_captures()
    return jsonify({"ok": True})
