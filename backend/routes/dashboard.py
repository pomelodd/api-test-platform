from flask import Blueprint, jsonify
from database import get_db

bp = Blueprint("dashboard", __name__, url_prefix="/api/dashboard")


@bp.get("/stats")
def stats():
    db = get_db()
    captures = db.execute("SELECT COUNT(*) FROM api_capture WHERE is_filtered=0").fetchone()[0]
    schemas = db.execute("SELECT COUNT(*) FROM api_schema").fetchone()[0]
    test_cases = db.execute("SELECT COUNT(*) FROM test_case WHERE enabled=1").fetchone()[0]
    runs = db.execute("SELECT COUNT(*) FROM test_run").fetchone()[0]

    last_run = db.execute(
        "SELECT * FROM test_run ORDER BY created_at DESC LIMIT 1"
    ).fetchone()

    return jsonify({
        "captures": captures,
        "schemas": schemas,
        "test_cases": test_cases,
        "runs": runs,
        "last_run": dict(last_run) if last_run else None,
    })
