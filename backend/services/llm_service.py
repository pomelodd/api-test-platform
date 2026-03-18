import json
import re
import os
from pathlib import Path

SETTINGS_FILE = Path(__file__).parent.parent / "settings.json"

DEFAULT_SETTINGS = {
    "api_key": os.environ.get("QWEN_API_KEY") or "sk-placeholder",
    "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
    "model": "glm-4.7",
}


def load_settings():
    if SETTINGS_FILE.exists():
        try:
            return {**DEFAULT_SETTINGS, **json.loads(SETTINGS_FILE.read_text())}
        except Exception:
            pass
    return dict(DEFAULT_SETTINGS)


def save_settings(data):
    merged = {**load_settings(), **data}
    SETTINGS_FILE.write_text(json.dumps(merged, indent=2))
    return merged


def get_client():
    from openai import OpenAI

    s = load_settings()
    return OpenAI(api_key=s["api_key"] or "sk-placeholder", base_url=s["base_url"])


def _chat(messages, json_mode=True):
    s = load_settings()
    client = get_client()
    kwargs = dict(
        model=s["model"],
        messages=messages,
        temperature=0.2,
    )
    if json_mode:
        kwargs["response_format"] = {"type": "json_object"}
    resp = client.chat.completions.create(**kwargs)
    return resp.choices[0].message.content


def _parse_json(text):
    """Extract JSON from text, handling markdown fences."""
    text = text.strip()
    # Remove markdown code fences
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    return json.loads(text)


def analyze_api(schema):
    prompt = f"""Analyze the following API endpoint and return a JSON object with these fields:
- api_purpose: string describing what this API does
- required_fields: list of required request parameters
- optional_fields: list of optional request parameters
- constraints: list of validation constraints (e.g. "id must be positive integer")
- risk_points: list of potential risks or edge cases
- exception_scenarios: list of exception scenarios to test
- business_domain: string describing the business domain

API Info:
Method: {schema['method']}
Path: {schema['path']}
Host: {schema['host']}
Request Body Schema: {json.dumps(schema.get('params_schema') or {}, ensure_ascii=False)}
Query Schema: {json.dumps(schema.get('query_schema') or {}, ensure_ascii=False)}
Response Schema: {json.dumps(schema.get('response_schema') or {}, ensure_ascii=False)}
Sample Count: {schema.get('sample_count', 0)}
"""
    text = _chat([{"role": "user", "content": prompt}])
    return _parse_json(text)


def generate_test_cases(schema):
    analysis = schema.get("analysis") or {}
    prompt = f"""Generate comprehensive test cases for the following API endpoint.
Return a JSON object with a "cases" array containing 8-15 test cases.

Each test case must have:
- name: string (concise test name)
- category: one of [normal, param_validation, boundary, permission, business]
- description: string (what this test verifies)
- method: HTTP method string
- path: URL path string
- headers: object (request headers, empty if none)
- query: object (query parameters, empty if none)
- body: object (request body, empty if none)
- expected_status: integer HTTP status code
- expected_body: object (expected response body fields, can be partial)
- expected_contains: list of strings/keys expected in response

Categories to cover:
- normal: happy path with valid data
- param_validation: missing/invalid required params
- boundary: edge values (empty string, zero, max int, very long string)
- permission: unauthorized access, missing auth token
- business: business logic rules and workflows

API Info:
Method: {schema['method']}
Path: {schema['path']}
Host: {schema['host']}
Request Body Schema: {json.dumps(schema.get('params_schema') or {}, ensure_ascii=False)}
Query Schema: {json.dumps(schema.get('query_schema') or {}, ensure_ascii=False)}
Analysis: {json.dumps(analysis, ensure_ascii=False)}
"""
    text = _chat([{"role": "user", "content": prompt}])
    data = _parse_json(text)
    if isinstance(data, list):
        return data
    return data.get("cases", data.get("test_cases", []))


def evaluate_result(test_case, actual_status, actual_body):
    prompt = f"""Evaluate this API test result and return a JSON object with:
- result: one of [passed, failed, suspect_bug]
- reason: string explaining the evaluation
- is_bug: boolean
- severity: one of [low, medium, high, critical] (only relevant if is_bug is true)
- suggested_cases: list of additional test case descriptions to add

Test Case:
Name: {test_case['name']}
Category: {test_case['category']}
Description: {test_case.get('description', '')}
Method: {test_case['method']} {test_case['path']}
Request Body: {json.dumps(test_case.get('body') or {}, ensure_ascii=False)}
Expected Status: {test_case['expected_status']}
Expected Body Fields: {json.dumps(test_case.get('expected_body') or {}, ensure_ascii=False)}
Expected Contains: {json.dumps(test_case.get('expected_contains') or [], ensure_ascii=False)}

Actual Result:
Status: {actual_status}
Body: {json.dumps(actual_body, ensure_ascii=False)[:2000]}
"""
    text = _chat([{"role": "user", "content": prompt}])
    return _parse_json(text)


def test_connection():
    try:
        text = _chat(
            [{"role": "user", "content": 'Reply with JSON: {"ok": true}'}],
            json_mode=True,
        )
        data = _parse_json(text)
        return True, data
    except Exception as e:
        return False, str(e)
