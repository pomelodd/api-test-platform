import json
from database import get_db


def row_to_dict(row):
    d = dict(row)
    for field in ("params_schema", "query_schema", "response_schema", "analysis"):
        if d.get(field):
            try:
                d[field] = json.loads(d[field])
            except (json.JSONDecodeError, TypeError):
                pass
    return d


def list_schemas():
    db = get_db()
    rows = db.execute(
        "SELECT * FROM api_schema ORDER BY updated_at DESC"
    ).fetchall()
    return [row_to_dict(r) for r in rows]


def get_schema(schema_id):
    db = get_db()
    row = db.execute(
        "SELECT * FROM api_schema WHERE id = ?", (schema_id,)
    ).fetchone()
    return row_to_dict(row) if row else None


def update_schema(schema_id, **kwargs):
    db = get_db()
    for k, v in kwargs.items():
        if isinstance(v, (dict, list)):
            kwargs[k] = json.dumps(v)
    kwargs["updated_at"] = "datetime('now')"
    set_clause = ", ".join(
        f"{k} = datetime('now')" if v == "datetime('now')" else f"{k} = ?"
        for k, v in kwargs.items()
    )
    values = [v for v in kwargs.values() if v != "datetime('now')"]
    values.append(schema_id)
    db.execute(f"UPDATE api_schema SET {set_clause} WHERE id = ?", values)
    db.commit()
