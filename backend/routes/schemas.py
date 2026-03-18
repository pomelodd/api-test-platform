import json
from flask import Blueprint, jsonify
from models.api_schema import list_schemas, get_schema, update_schema
from services import llm_service
from models.test_case import insert_case

bp = Blueprint("schemas", __name__, url_prefix="/api/schemas")


@bp.get("")
def get_schemas():
    return jsonify(list_schemas())


@bp.post("/<int:schema_id>/analyze")
def analyze_schema(schema_id):
    schema = get_schema(schema_id)
    if not schema:
        return jsonify({"error": "Not found"}), 404
    try:
        analysis = llm_service.analyze_api(schema)
        update_schema(schema_id, analysis=analysis, status="analyzed")
        return jsonify({"analysis": analysis})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@bp.post("/<int:schema_id>/generate-cases")
def generate_cases(schema_id):
    schema = get_schema(schema_id)
    if not schema:
        return jsonify({"error": "Not found"}), 404
    try:
        cases = llm_service.generate_test_cases(schema)
        created = []
        for c in cases:
            case_data = {
                "schema_id": schema_id,
                "name": c.get("name", "Unnamed"),
                "category": c.get("category", "normal"),
                "description": c.get("description", ""),
                "method": c.get("method", schema["method"]),
                "path": c.get("path", schema["path"]),
                "headers": c.get("headers") or {},
                "query": c.get("query") or {},
                "body": c.get("body") or {},
                "expected_status": c.get("expected_status", 200),
                "expected_body": c.get("expected_body") or {},
                "expected_contains": c.get("expected_contains") or [],
            }
            case_id = insert_case(case_data)
            created.append(case_id)
        update_schema(schema_id, status="cases_generated")
        return jsonify({"created": len(created), "ids": created})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@bp.post("/analyze-all")
def analyze_all():
    schemas = list_schemas()
    results = []
    for s in schemas:
        if s.get("status") == "captured":
            try:
                analysis = llm_service.analyze_api(s)
                update_schema(s["id"], analysis=analysis, status="analyzed")
                results.append({"id": s["id"], "ok": True})
            except Exception as e:
                results.append({"id": s["id"], "ok": False, "error": str(e)})
    return jsonify({"results": results})
