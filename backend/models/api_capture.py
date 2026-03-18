import json
from database import get_db


def row_to_dict(row):
    d = dict(row)
    for field in ("headers", "query", "body", "response_body"):
        if d.get(field):
            try:
                d[field] = json.loads(d[field])
            except (json.JSONDecodeError, TypeError):
                pass
    return d


def list_captures(page=1, per_page=50, show_filtered=False):
    db = get_db()
    offset = (page - 1) * per_page
    where = "" if show_filtered else "WHERE is_filtered = 0"
    rows = db.execute(
        f"SELECT * FROM api_capture {where} ORDER BY created_at DESC LIMIT ? OFFSET ?",
        (per_page, offset),
    ).fetchall()
    total = db.execute(
        f"SELECT COUNT(*) FROM api_capture {where}"
    ).fetchone()[0]
    return [row_to_dict(r) for r in rows], total


def insert_captures(captures):
    db = get_db()
    inserted = 0
    for c in captures:
        resp = c.get("response", {}) or {}
        db.execute(
            """INSERT INTO api_capture
               (method, url, path, host, headers, query, body,
                response_status, response_body, page, user_action, timestamp)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
            (
                c.get("method", "GET").upper(),
                c.get("url", ""),
                c.get("path", "") or _extract_path(c.get("url", "")),
                c.get("host", "") or _extract_host(c.get("url", "")),
                json.dumps(c.get("headers") or {}),
                json.dumps(c.get("query") or {}),
                json.dumps(c.get("body") or {}),
                resp.get("status"),
                json.dumps(resp.get("body") or {}),
                c.get("page"),
                c.get("user_action"),
                c.get("timestamp"),
            ),
        )
        inserted += 1
    db.commit()
    return inserted


def clear_captures():
    db = get_db()
    db.execute("DELETE FROM api_capture")
    db.commit()


def _extract_path(url):
    try:
        from urllib.parse import urlparse
        return urlparse(url).path or "/"
    except Exception:
        return "/"


def _extract_host(url):
    try:
        from urllib.parse import urlparse
        p = urlparse(url)
        return f"{p.scheme}://{p.netloc}"
    except Exception:
        return ""
