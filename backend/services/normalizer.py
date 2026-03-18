import json
import re
from urllib.parse import urlparse
from database import get_db

NOISE_PATTERNS = [
    r"/metrics", r"/health", r"/heartbeat", r"/ping",
    r"/log(s)?", r"/tracking", r"/analytics",
    r"/favicon", r"/static", r"/assets",
]

_noise_re = re.compile("|".join(NOISE_PATTERNS), re.IGNORECASE)


def _is_noise(path):
    return bool(_noise_re.search(path))


def infer_schema(obj, prefix=""):
    """Recursively infer {field: type} from a dict/list value."""
    result = {}
    if isinstance(obj, dict):
        for k, v in obj.items():
            key = f"{prefix}.{k}" if prefix else k
            if isinstance(v, (dict, list)):
                result.update(infer_schema(v, key))
            else:
                result[key] = type(v).__name__
    elif isinstance(obj, list):
        for i, v in enumerate(obj[:1]):  # sample first element
            result.update(infer_schema(v, f"{prefix}[]"))
    return result


def merge_schemas(existing, new):
    """Union two schema dicts; new-only fields get '?' suffix."""
    merged = dict(existing)
    for k, v in new.items():
        if k not in merged:
            merged[k + "?"] = v
        else:
            if merged[k] != v:
                merged[k] = f"{merged[k]}|{v}"
    return merged


def normalize_captures():
    db = get_db()
    captures = db.execute(
        "SELECT * FROM api_capture WHERE is_filtered = 0 AND schema_id IS NULL"
    ).fetchall()

    stats = {"filtered": 0, "grouped": 0, "schemas_created": 0, "schemas_updated": 0}

    for cap in captures:
        path = cap["path"] or _extract_path(cap["url"])
        host = cap["host"] or _extract_host(cap["url"])

        if _is_noise(path):
            db.execute(
                "UPDATE api_capture SET is_filtered=1, filter_reason=? WHERE id=?",
                ("noise pattern", cap["id"]),
            )
            stats["filtered"] += 1
            continue

        method = cap["method"].upper()

        # Find or create schema
        schema = db.execute(
            "SELECT * FROM api_schema WHERE method=? AND path=? AND host=?",
            (method, path, host),
        ).fetchone()

        body = {}
        query = {}
        response_body = {}
        try:
            body = json.loads(cap["body"] or "{}")
        except Exception:
            pass
        try:
            query = json.loads(cap["query"] or "{}")
        except Exception:
            pass
        try:
            response_body = json.loads(cap["response_body"] or "{}")
        except Exception:
            pass

        new_params = infer_schema(body)
        new_query = infer_schema(query)
        new_response = infer_schema(response_body)

        if schema is None:
            cur = db.execute(
                """INSERT INTO api_schema
                   (method, path, host, params_schema, query_schema, response_schema, sample_count)
                   VALUES (?,?,?,?,?,?,1)""",
                (method, path, host,
                 json.dumps(new_params),
                 json.dumps(new_query),
                 json.dumps(new_response)),
            )
            schema_id = cur.lastrowid
            stats["schemas_created"] += 1
        else:
            schema_id = schema["id"]
            existing_params = json.loads(schema["params_schema"] or "{}")
            existing_query = json.loads(schema["query_schema"] or "{}")
            existing_response = json.loads(schema["response_schema"] or "{}")

            merged_params = merge_schemas(existing_params, new_params)
            merged_query = merge_schemas(existing_query, new_query)
            merged_response = merge_schemas(existing_response, new_response)

            db.execute(
                """UPDATE api_schema
                   SET params_schema=?, query_schema=?, response_schema=?,
                       sample_count=sample_count+1, updated_at=datetime('now')
                   WHERE id=?""",
                (json.dumps(merged_params), json.dumps(merged_query),
                 json.dumps(merged_response), schema_id),
            )
            stats["schemas_updated"] += 1

        db.execute(
            "UPDATE api_capture SET schema_id=? WHERE id=?",
            (schema_id, cap["id"]),
        )
        stats["grouped"] += 1

    db.commit()
    return stats


def _extract_path(url):
    try:
        return urlparse(url).path or "/"
    except Exception:
        return "/"


def _extract_host(url):
    try:
        p = urlparse(url)
        return f"{p.scheme}://{p.netloc}"
    except Exception:
        return ""
