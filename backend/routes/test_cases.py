from flask import Blueprint, request, jsonify
from models.test_case import list_cases, get_case, update_case, delete_case, batch_delete_cases

bp = Blueprint("test_cases", __name__, url_prefix="/api/test-cases")


@bp.get("")
def get_cases():
    schema_id = request.args.get("schema_id", type=int)
    category = request.args.get("category")
    return jsonify(list_cases(schema_id, category))


@bp.put("/<int:case_id>")
def update(case_id):
    case = get_case(case_id)
    if not case:
        return jsonify({"error": "Not found"}), 404
    data = request.get_json(force=True)
    update_case(case_id, data)
    return jsonify(get_case(case_id))


@bp.delete("/<int:case_id>")
def delete(case_id):
    delete_case(case_id)
    return jsonify({"ok": True})


@bp.post("/batch-delete")
def batch_delete():
    data = request.get_json(force=True)
    ids = data.get("ids", [])
    if not ids:
        return jsonify({"error": "No ids provided"}), 400
    batch_delete_cases(ids)
    return jsonify({"deleted": len(ids)})
