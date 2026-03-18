from flask import Blueprint, request, jsonify, current_app
from models.test_run import list_runs, get_run, get_run_with_results, create_run, delete_run
from services.executor import execute_run

bp = Blueprint("test_runs", __name__, url_prefix="/api/test-runs")


@bp.get("")
def get_runs():
    return jsonify(list_runs())


@bp.post("")
def create():
    data = request.get_json(force=True)
    name = data.get("name", "Test Run")
    base_url = data.get("base_url", "")
    if not base_url:
        return jsonify({"error": "base_url is required"}), 400
    headers = data.get("headers") or {}
    use_llm = data.get("use_llm_evaluation", False)

    run_id = create_run(name, base_url, headers)
    app = current_app._get_current_object()
    execute_run(run_id, use_llm_evaluation=use_llm, app=app)
    return jsonify({"id": run_id, "status": "running"})


@bp.get("/<int:run_id>")
def get_run_detail(run_id):
    run = get_run_with_results(run_id)
    if not run:
        return jsonify({"error": "Not found"}), 404
    return jsonify(run)


@bp.delete("/<int:run_id>")
def delete(run_id):
    delete_run(run_id)
    return jsonify({"ok": True})
