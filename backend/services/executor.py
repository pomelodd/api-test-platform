import time
import threading
import requests as http_requests
from models.test_case import list_cases
from models.test_run import update_run, insert_result, get_run
from services import llm_service


def _assert_result(test_case, actual_status, actual_body):
    """Basic assertion without LLM."""
    expected_status = test_case.get("expected_status", 200)
    if actual_status != expected_status:
        return "failed"
    contains = test_case.get("expected_contains") or []
    if isinstance(actual_body, dict):
        for key in contains:
            if key not in actual_body:
                return "failed"
    return "passed"


def _execute_case(test_case, base_url, global_headers, use_llm_evaluation):
    method = test_case["method"].upper()
    path = test_case["path"]
    url = base_url.rstrip("/") + path

    headers = {**global_headers, **(test_case.get("headers") or {})}
    query = test_case.get("query") or {}
    body = test_case.get("body") or {}

    start = time.time()
    actual_status = None
    actual_body = {}
    actual_headers = {}
    error_message = None

    try:
        resp = http_requests.request(
            method, url,
            headers=headers,
            params=query,
            json=body if body else None,
            timeout=30,
        )
        actual_status = resp.status_code
        actual_headers = dict(resp.headers)
        try:
            actual_body = resp.json()
        except Exception:
            actual_body = {"_text": resp.text[:2000]}
    except Exception as e:
        error_message = str(e)

    duration_ms = int((time.time() - start) * 1000)

    evaluation = {}
    if error_message:
        status = "error"
    elif use_llm_evaluation:
        try:
            evaluation = llm_service.evaluate_result(
                test_case, actual_status, actual_body
            )
            status = evaluation.get("result", "failed")
        except Exception as e:
            evaluation = {"error": str(e)}
            status = _assert_result(test_case, actual_status, actual_body)
    else:
        status = _assert_result(test_case, actual_status, actual_body)

    return status, actual_status, actual_body, actual_headers, duration_ms, evaluation, error_message


def execute_run(run_id, use_llm_evaluation=False, app=None):
    def _run():
        ctx = app.app_context() if app else None
        if ctx:
            ctx.push()
        try:
            run = get_run(run_id)
            if not run:
                return

            update_run(run_id, status="running")

            global_headers = run.get("headers") or {}
            base_url = run["base_url"]

            cases = list_cases()
            enabled_cases = [c for c in cases if c.get("enabled", 1)]

            total = len(enabled_cases)
            passed = failed = errored = 0

            update_run(run_id, total=total)

            for tc in enabled_cases:
                status, actual_status, actual_body, actual_headers, duration_ms, evaluation, error_message = \
                    _execute_case(tc, base_url, global_headers, use_llm_evaluation)

                insert_result(
                    run_id=run_id,
                    case_id=tc["id"],
                    status=status,
                    actual_status=actual_status,
                    actual_body=actual_body,
                    actual_headers=actual_headers,
                    duration_ms=duration_ms,
                    evaluation=evaluation,
                    error_message=error_message,
                )

                if status == "passed":
                    passed += 1
                elif status == "error":
                    errored += 1
                else:
                    failed += 1

            update_run(
                run_id,
                status="completed",
                total=total,
                passed=passed,
                failed=failed,
                errored=errored,
                completed_at="datetime('now')",
            )
        except Exception as e:
            update_run(run_id, status="failed")
        finally:
            if ctx:
                ctx.pop()

    t = threading.Thread(target=_run, daemon=True)
    t.start()
