import json
from database import get_db


def _run_row(row):
    d = dict(row)
    if d.get("headers"):
        try:
            d["headers"] = json.loads(d["headers"])
        except (json.JSONDecodeError, TypeError):
            pass
    return d


def _result_row(row):
    d = dict(row)
    for field in ("actual_body", "actual_headers", "evaluation"):
        if d.get(field):
            try:
                d[field] = json.loads(d[field])
            except (json.JSONDecodeError, TypeError):
                pass
    return d


def list_runs():
    db = get_db()
    rows = db.execute(
        "SELECT * FROM test_run ORDER BY created_at DESC"
    ).fetchall()
    return [_run_row(r) for r in rows]


def get_run(run_id):
    db = get_db()
    row = db.execute("SELECT * FROM test_run WHERE id = ?", (run_id,)).fetchone()
    return _run_row(row) if row else None


def get_run_with_results(run_id):
    db = get_db()
    run = db.execute("SELECT * FROM test_run WHERE id = ?", (run_id,)).fetchone()
    if not run:
        return None
    results = db.execute(
        """SELECT tr.*, tc.name as case_name, tc.category, tc.path, tc.method
           FROM test_result tr
           JOIN test_case tc ON tr.case_id = tc.id
           WHERE tr.run_id = ?
           ORDER BY tr.id""",
        (run_id,),
    ).fetchall()
    data = _run_row(run)
    data["results"] = [_result_row(r) for r in results]
    return data


def create_run(name, base_url, headers):
    db = get_db()
    cur = db.execute(
        "INSERT INTO test_run (name, base_url, headers) VALUES (?,?,?)",
        (name, base_url, json.dumps(headers or {})),
    )
    db.commit()
    return cur.lastrowid


def update_run(run_id, **kwargs):
    db = get_db()
    if "headers" in kwargs and isinstance(kwargs["headers"], dict):
        kwargs["headers"] = json.dumps(kwargs["headers"])
    # Support SQL expressions like "datetime('now')" by detecting sentinel string
    set_parts = []
    values = []
    for k, v in kwargs.items():
        if v == "datetime('now')":
            set_parts.append(f"{k} = datetime('now')")
        else:
            set_parts.append(f"{k} = ?")
            values.append(v)
    values.append(run_id)
    db.execute(f"UPDATE test_run SET {', '.join(set_parts)} WHERE id = ?", values)
    db.commit()


def insert_result(run_id, case_id, status, actual_status, actual_body,
                  actual_headers, duration_ms, evaluation, error_message):
    db = get_db()
    db.execute(
        """INSERT INTO test_result
           (run_id, case_id, status, actual_status, actual_body,
            actual_headers, duration_ms, evaluation, error_message)
           VALUES (?,?,?,?,?,?,?,?,?)""",
        (
            run_id, case_id, status, actual_status,
            json.dumps(actual_body or {}),
            json.dumps(actual_headers or {}),
            duration_ms,
            json.dumps(evaluation or {}),
            error_message,
        ),
    )
    db.commit()


def delete_run(run_id):
    db = get_db()
    db.execute("DELETE FROM test_run WHERE id = ?", (run_id,))
    db.commit()
