import json
from database import get_db


def row_to_dict(row):
    d = dict(row)
    for field in ("headers", "query", "body", "expected_body", "expected_contains"):
        if d.get(field) is not None:
            try:
                d[field] = json.loads(d[field])
            except (json.JSONDecodeError, TypeError):
                pass
    return d


def list_cases(schema_id=None, category=None):
    db = get_db()
    where_parts = []
    params = []
    if schema_id:
        where_parts.append("schema_id = ?")
        params.append(schema_id)
    if category:
        where_parts.append("category = ?")
        params.append(category)
    where = ("WHERE " + " AND ".join(where_parts)) if where_parts else ""
    rows = db.execute(
        f"SELECT * FROM test_case {where} ORDER BY schema_id, category, id",
        params,
    ).fetchall()
    return [row_to_dict(r) for r in rows]


def get_case(case_id):
    db = get_db()
    row = db.execute("SELECT * FROM test_case WHERE id = ?", (case_id,)).fetchone()
    return row_to_dict(row) if row else None


def insert_case(data):
    db = get_db()
    cur = db.execute(
        """INSERT INTO test_case
           (schema_id, name, category, description, method, path,
            headers, query, body, expected_status, expected_body, expected_contains)
           VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
        (
            data["schema_id"],
            data["name"],
            data.get("category", "normal"),
            data.get("description", ""),
            data["method"],
            data["path"],
            json.dumps(data.get("headers") or {}),
            json.dumps(data.get("query") or {}),
            json.dumps(data.get("body") or {}),
            data.get("expected_status", 200),
            json.dumps(data.get("expected_body") or {}),
            json.dumps(data.get("expected_contains") or []),
        ),
    )
    db.commit()
    return cur.lastrowid


def update_case(case_id, data):
    db = get_db()
    fields = ["name", "category", "description", "method", "path",
              "headers", "query", "body", "expected_status",
              "expected_body", "expected_contains", "enabled"]
    set_parts = []
    values = []
    for f in fields:
        if f in data:
            set_parts.append(f"{f} = ?")
            v = data[f]
            if isinstance(v, (dict, list)):
                v = json.dumps(v)
            values.append(v)
    if not set_parts:
        return
    values.append(case_id)
    db.execute(f"UPDATE test_case SET {', '.join(set_parts)} WHERE id = ?", values)
    db.commit()


def delete_case(case_id):
    db = get_db()
    db.execute("DELETE FROM test_case WHERE id = ?", (case_id,))
    db.commit()


def batch_delete_cases(ids):
    db = get_db()
    db.execute(f"DELETE FROM test_case WHERE id IN ({','.join('?' * len(ids))})", ids)
    db.commit()
