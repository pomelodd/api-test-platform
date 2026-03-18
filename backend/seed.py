"""Seed script: insert realistic sample data for UI preview."""
import json
import sqlite3
from pathlib import Path

DB = Path(__file__).parent / "api_test.db"
conn = sqlite3.connect(DB)
conn.execute("PRAGMA foreign_keys=ON")
c = conn.cursor()

# ── 1. api_capture ────────────────────────────────────────────────────────────
captures = [
    # POST /api/users
    {
        "method": "POST", "url": "https://api.example.com/api/users",
        "path": "/api/users", "host": "https://api.example.com",
        "headers": {"Content-Type": "application/json", "Authorization": "Bearer tok_abc"},
        "query": {},
        "body": {"username": "alice", "email": "alice@example.com", "role": "user"},
        "response_status": 201,
        "response_body": {"id": 1, "username": "alice", "email": "alice@example.com", "role": "user", "created_at": "2026-03-01T08:00:00Z"},
        "page": "user-management", "user_action": "create user", "timestamp": "2026-03-01T08:00:00Z",
    },
    {
        "method": "POST", "url": "https://api.example.com/api/users",
        "path": "/api/users", "host": "https://api.example.com",
        "headers": {"Content-Type": "application/json", "Authorization": "Bearer tok_abc"},
        "query": {},
        "body": {"username": "bob", "email": "bob@example.com", "role": "admin"},
        "response_status": 201,
        "response_body": {"id": 2, "username": "bob", "email": "bob@example.com", "role": "admin", "created_at": "2026-03-01T08:05:00Z"},
        "page": "user-management", "user_action": "create user", "timestamp": "2026-03-01T08:05:00Z",
    },
    # GET /api/users
    {
        "method": "GET", "url": "https://api.example.com/api/users",
        "path": "/api/users", "host": "https://api.example.com",
        "headers": {"Authorization": "Bearer tok_abc"},
        "query": {"page": "1", "limit": "20"},
        "body": {},
        "response_status": 200,
        "response_body": {"items": [{"id": 1, "username": "alice"}, {"id": 2, "username": "bob"}], "total": 2},
        "page": "user-management", "user_action": "list users", "timestamp": "2026-03-01T08:10:00Z",
    },
    # GET /api/users/{id}
    {
        "method": "GET", "url": "https://api.example.com/api/users/1",
        "path": "/api/users/1", "host": "https://api.example.com",
        "headers": {"Authorization": "Bearer tok_abc"},
        "query": {},
        "body": {},
        "response_status": 200,
        "response_body": {"id": 1, "username": "alice", "email": "alice@example.com", "role": "user"},
        "page": "user-detail", "user_action": "view user", "timestamp": "2026-03-01T08:12:00Z",
    },
    # POST /api/auth/login
    {
        "method": "POST", "url": "https://api.example.com/api/auth/login",
        "path": "/api/auth/login", "host": "https://api.example.com",
        "headers": {"Content-Type": "application/json"},
        "query": {},
        "body": {"username": "alice", "password": "secret123"},
        "response_status": 200,
        "response_body": {"token": "tok_abc", "expires_in": 3600, "user": {"id": 1, "username": "alice"}},
        "page": "login", "user_action": "login", "timestamp": "2026-03-01T07:59:00Z",
    },
    {
        "method": "POST", "url": "https://api.example.com/api/auth/login",
        "path": "/api/auth/login", "host": "https://api.example.com",
        "headers": {"Content-Type": "application/json"},
        "query": {},
        "body": {"username": "bob", "password": "pass456"},
        "response_status": 200,
        "response_body": {"token": "tok_xyz", "expires_in": 3600, "user": {"id": 2, "username": "bob"}},
        "page": "login", "user_action": "login", "timestamp": "2026-03-01T08:04:00Z",
    },
    # GET /api/products
    {
        "method": "GET", "url": "https://api.example.com/api/products",
        "path": "/api/products", "host": "https://api.example.com",
        "headers": {"Authorization": "Bearer tok_abc"},
        "query": {"category": "electronics", "page": "1"},
        "body": {},
        "response_status": 200,
        "response_body": {"items": [{"id": 101, "name": "Laptop", "price": 999.99, "stock": 50}], "total": 1},
        "page": "product-list", "user_action": "browse products", "timestamp": "2026-03-01T09:00:00Z",
    },
    {
        "method": "GET", "url": "https://api.example.com/api/products",
        "path": "/api/products", "host": "https://api.example.com",
        "headers": {"Authorization": "Bearer tok_abc"},
        "query": {"category": "books", "page": "1"},
        "body": {},
        "response_status": 200,
        "response_body": {"items": [{"id": 202, "name": "Clean Code", "price": 35.00, "stock": 200}], "total": 1},
        "page": "product-list", "user_action": "browse products", "timestamp": "2026-03-01T09:05:00Z",
    },
    # POST /api/orders
    {
        "method": "POST", "url": "https://api.example.com/api/orders",
        "path": "/api/orders", "host": "https://api.example.com",
        "headers": {"Content-Type": "application/json", "Authorization": "Bearer tok_abc"},
        "query": {},
        "body": {"user_id": 1, "items": [{"product_id": 101, "quantity": 1}], "payment_method": "credit_card"},
        "response_status": 201,
        "response_body": {"order_id": "ORD-001", "status": "pending", "total": 999.99},
        "page": "checkout", "user_action": "place order", "timestamp": "2026-03-01T09:30:00Z",
    },
    # GET /api/orders
    {
        "method": "GET", "url": "https://api.example.com/api/orders",
        "path": "/api/orders", "host": "https://api.example.com",
        "headers": {"Authorization": "Bearer tok_abc"},
        "query": {"user_id": "1", "status": "pending"},
        "body": {},
        "response_status": 200,
        "response_body": {"items": [{"order_id": "ORD-001", "status": "pending", "total": 999.99}], "total": 1},
        "page": "order-list", "user_action": "view orders", "timestamp": "2026-03-01T09:31:00Z",
    },
    # noise — should be filtered
    {
        "method": "GET", "url": "https://api.example.com/health",
        "path": "/health", "host": "https://api.example.com",
        "headers": {}, "query": {}, "body": {},
        "response_status": 200, "response_body": {"status": "ok"},
        "page": None, "user_action": None, "timestamp": "2026-03-01T09:00:05Z",
    },
    {
        "method": "GET", "url": "https://api.example.com/metrics",
        "path": "/metrics", "host": "https://api.example.com",
        "headers": {}, "query": {}, "body": {},
        "response_status": 200, "response_body": {},
        "page": None, "user_action": None, "timestamp": "2026-03-01T09:00:10Z",
    },
]

for cap in captures:
    c.execute(
        """INSERT INTO api_capture
           (method, url, path, host, headers, query, body,
            response_status, response_body, page, user_action, timestamp, created_at)
           VALUES (?,?,?,?,?,?,?,?,?,?,?,?,datetime('now'))""",
        (
            cap["method"], cap["url"], cap["path"], cap["host"],
            json.dumps(cap["headers"]), json.dumps(cap["query"]), json.dumps(cap["body"]),
            cap["response_status"], json.dumps(cap["response_body"]),
            cap.get("page"), cap.get("user_action"), cap.get("timestamp"),
        ),
    )
print(f"Inserted {len(captures)} captures")

# ── 2. api_schema ─────────────────────────────────────────────────────────────
schemas = [
    {
        "method": "POST", "path": "/api/auth/login", "host": "https://api.example.com",
        "params_schema": {"username": "str", "password": "str"},
        "query_schema": {},
        "response_schema": {"token": "str", "expires_in": "int", "user.id": "int", "user.username": "str"},
        "sample_count": 2, "status": "analyzed",
        "analysis": {
            "api_purpose": "Authenticate a user with username and password, returning a JWT token",
            "required_fields": ["username", "password"],
            "optional_fields": [],
            "constraints": ["username must be non-empty", "password must be at least 6 characters"],
            "risk_points": ["brute-force attack", "credential stuffing", "SQL injection in username"],
            "exception_scenarios": ["wrong password", "non-existent user", "account locked", "empty credentials"],
            "business_domain": "Authentication",
        },
    },
    {
        "method": "POST", "path": "/api/users", "host": "https://api.example.com",
        "params_schema": {"username": "str", "email": "str", "role": "str"},
        "query_schema": {},
        "response_schema": {"id": "int", "username": "str", "email": "str", "role": "str", "created_at": "str"},
        "sample_count": 2, "status": "cases_generated",
        "analysis": {
            "api_purpose": "Create a new user account with username, email, and role",
            "required_fields": ["username", "email"],
            "optional_fields": ["role"],
            "constraints": ["email must be valid format", "username must be unique", "role must be one of: user, admin, moderator"],
            "risk_points": ["duplicate email registration", "role escalation", "XSS in username field"],
            "exception_scenarios": ["duplicate username", "invalid email format", "missing required fields", "invalid role value"],
            "business_domain": "User Management",
        },
    },
    {
        "method": "GET", "path": "/api/users", "host": "https://api.example.com",
        "params_schema": {},
        "query_schema": {"page": "str", "limit": "str"},
        "response_schema": {"items[]id": "int", "items[]username": "str", "total": "int"},
        "sample_count": 1, "status": "analyzed",
        "analysis": {
            "api_purpose": "List all users with pagination support",
            "required_fields": [],
            "optional_fields": ["page", "limit"],
            "constraints": ["page must be positive integer", "limit max is 100"],
            "risk_points": ["unauthorized access to user list", "information disclosure"],
            "exception_scenarios": ["unauthenticated request", "invalid page value", "limit exceeds maximum"],
            "business_domain": "User Management",
        },
    },
    {
        "method": "POST", "path": "/api/orders", "host": "https://api.example.com",
        "params_schema": {"user_id": "int", "items[]product_id": "int", "items[]quantity": "int", "payment_method": "str"},
        "query_schema": {},
        "response_schema": {"order_id": "str", "status": "str", "total": "float"},
        "sample_count": 1, "status": "captured",
        "analysis": {},
    },
    {
        "method": "GET", "path": "/api/products", "host": "https://api.example.com",
        "params_schema": {},
        "query_schema": {"category": "str", "page": "str"},
        "response_schema": {"items[]id": "int", "items[]name": "str", "items[]price": "float", "items[]stock": "int", "total": "int"},
        "sample_count": 2, "status": "cases_generated",
        "analysis": {
            "api_purpose": "Retrieve a paginated list of products, optionally filtered by category",
            "required_fields": [],
            "optional_fields": ["category", "page"],
            "constraints": ["category must be a valid category name"],
            "risk_points": ["missing auth bypass", "category injection"],
            "exception_scenarios": ["invalid category", "page out of range", "unauthenticated request"],
            "business_domain": "Product Catalog",
        },
    },
]

schema_ids = []
for s in schemas:
    c.execute(
        """INSERT INTO api_schema
           (method, path, host, params_schema, query_schema, response_schema,
            sample_count, analysis, status, created_at, updated_at)
           VALUES (?,?,?,?,?,?,?,?,?,datetime('now'),datetime('now'))""",
        (
            s["method"], s["path"], s["host"],
            json.dumps(s["params_schema"]), json.dumps(s["query_schema"]),
            json.dumps(s["response_schema"]), s["sample_count"],
            json.dumps(s["analysis"]), s["status"],
        ),
    )
    schema_ids.append(c.lastrowid)
print(f"Inserted {len(schemas)} schemas (ids: {schema_ids})")

# ── 3. test_case ──────────────────────────────────────────────────────────────
# schema_ids[0] = POST /api/auth/login  (analyzed)
# schema_ids[1] = POST /api/users       (cases_generated)
# schema_ids[4] = GET  /api/products    (cases_generated)

test_cases = [
    # --- POST /api/auth/login ---
    {
        "schema_id": schema_ids[0], "name": "Login with valid credentials", "category": "normal",
        "description": "Happy path: correct username and password returns a token",
        "method": "POST", "path": "/api/auth/login",
        "headers": {"Content-Type": "application/json"},
        "query": {}, "body": {"username": "alice", "password": "secret123"},
        "expected_status": 200, "expected_body": {"token": ""}, "expected_contains": ["token", "expires_in"],
    },
    {
        "schema_id": schema_ids[0], "name": "Login with wrong password", "category": "param_validation",
        "description": "Incorrect password should return 401",
        "method": "POST", "path": "/api/auth/login",
        "headers": {"Content-Type": "application/json"},
        "query": {}, "body": {"username": "alice", "password": "wrongpass"},
        "expected_status": 401, "expected_body": {}, "expected_contains": [],
    },
    {
        "schema_id": schema_ids[0], "name": "Login with empty username", "category": "param_validation",
        "description": "Missing username should return 400",
        "method": "POST", "path": "/api/auth/login",
        "headers": {"Content-Type": "application/json"},
        "query": {}, "body": {"username": "", "password": "secret123"},
        "expected_status": 400, "expected_body": {}, "expected_contains": [],
    },
    {
        "schema_id": schema_ids[0], "name": "Login with non-existent user", "category": "boundary",
        "description": "User that does not exist should return 401 or 404",
        "method": "POST", "path": "/api/auth/login",
        "headers": {"Content-Type": "application/json"},
        "query": {}, "body": {"username": "nobody_xyz", "password": "anypass"},
        "expected_status": 401, "expected_body": {}, "expected_contains": [],
    },
    {
        "schema_id": schema_ids[0], "name": "Login without body", "category": "param_validation",
        "description": "Empty body should return 400",
        "method": "POST", "path": "/api/auth/login",
        "headers": {"Content-Type": "application/json"},
        "query": {}, "body": {},
        "expected_status": 400, "expected_body": {}, "expected_contains": [],
    },
    # --- POST /api/users ---
    {
        "schema_id": schema_ids[1], "name": "Create user with valid data", "category": "normal",
        "description": "Happy path: all required fields returns 201",
        "method": "POST", "path": "/api/users",
        "headers": {"Content-Type": "application/json", "Authorization": "Bearer tok_abc"},
        "query": {}, "body": {"username": "charlie", "email": "charlie@example.com", "role": "user"},
        "expected_status": 201, "expected_body": {}, "expected_contains": ["id", "username"],
    },
    {
        "schema_id": schema_ids[1], "name": "Create user with invalid email", "category": "param_validation",
        "description": "Malformed email address should return 400",
        "method": "POST", "path": "/api/users",
        "headers": {"Content-Type": "application/json", "Authorization": "Bearer tok_abc"},
        "query": {}, "body": {"username": "dave", "email": "not-an-email", "role": "user"},
        "expected_status": 400, "expected_body": {}, "expected_contains": [],
    },
    {
        "schema_id": schema_ids[1], "name": "Create user without auth", "category": "permission",
        "description": "Request without Authorization header should return 401",
        "method": "POST", "path": "/api/users",
        "headers": {"Content-Type": "application/json"},
        "query": {}, "body": {"username": "eve", "email": "eve@example.com"},
        "expected_status": 401, "expected_body": {}, "expected_contains": [],
    },
    {
        "schema_id": schema_ids[1], "name": "Create user with very long username", "category": "boundary",
        "description": "Username exceeding max length should return 400",
        "method": "POST", "path": "/api/users",
        "headers": {"Content-Type": "application/json", "Authorization": "Bearer tok_abc"},
        "query": {}, "body": {"username": "a" * 256, "email": "long@example.com", "role": "user"},
        "expected_status": 400, "expected_body": {}, "expected_contains": [],
    },
    {
        "schema_id": schema_ids[1], "name": "Create duplicate username", "category": "business",
        "description": "Registering an already-existing username should return 409",
        "method": "POST", "path": "/api/users",
        "headers": {"Content-Type": "application/json", "Authorization": "Bearer tok_abc"},
        "query": {}, "body": {"username": "alice", "email": "alice2@example.com", "role": "user"},
        "expected_status": 409, "expected_body": {}, "expected_contains": [],
    },
    {
        "schema_id": schema_ids[1], "name": "Create user with admin role escalation", "category": "permission",
        "description": "Non-admin user should not be able to assign admin role",
        "method": "POST", "path": "/api/users",
        "headers": {"Content-Type": "application/json", "Authorization": "Bearer tok_abc"},
        "query": {}, "body": {"username": "hacker", "email": "hacker@example.com", "role": "admin"},
        "expected_status": 403, "expected_body": {}, "expected_contains": [],
    },
    # --- GET /api/products ---
    {
        "schema_id": schema_ids[4], "name": "List products - no filter", "category": "normal",
        "description": "Default product listing should return items and total",
        "method": "GET", "path": "/api/products",
        "headers": {"Authorization": "Bearer tok_abc"},
        "query": {}, "body": {},
        "expected_status": 200, "expected_body": {}, "expected_contains": ["items", "total"],
    },
    {
        "schema_id": schema_ids[4], "name": "List products by category", "category": "normal",
        "description": "Filter by valid category should return matching products",
        "method": "GET", "path": "/api/products",
        "headers": {"Authorization": "Bearer tok_abc"},
        "query": {"category": "electronics"}, "body": {},
        "expected_status": 200, "expected_body": {}, "expected_contains": ["items"],
    },
    {
        "schema_id": schema_ids[4], "name": "List products unauthenticated", "category": "permission",
        "description": "Request without token should return 401",
        "method": "GET", "path": "/api/products",
        "headers": {}, "query": {}, "body": {},
        "expected_status": 401, "expected_body": {}, "expected_contains": [],
    },
    {
        "schema_id": schema_ids[4], "name": "List products with invalid category", "category": "boundary",
        "description": "Unknown category should return 400 or empty list",
        "method": "GET", "path": "/api/products",
        "headers": {"Authorization": "Bearer tok_abc"},
        "query": {"category": "zzz_invalid_cat"}, "body": {},
        "expected_status": 200, "expected_body": {"total": 0}, "expected_contains": ["items"],
    },
    {
        "schema_id": schema_ids[4], "name": "List products with page=0", "category": "boundary",
        "description": "Page 0 or negative should return 400",
        "method": "GET", "path": "/api/products",
        "headers": {"Authorization": "Bearer tok_abc"},
        "query": {"page": "0"}, "body": {},
        "expected_status": 400, "expected_body": {}, "expected_contains": [],
    },
]

case_ids = []
for tc in test_cases:
    c.execute(
        """INSERT INTO test_case
           (schema_id, name, category, description, method, path,
            headers, query, body, expected_status, expected_body, expected_contains,
            enabled, created_at)
           VALUES (?,?,?,?,?,?,?,?,?,?,?,?,1,datetime('now'))""",
        (
            tc["schema_id"], tc["name"], tc["category"], tc["description"],
            tc["method"], tc["path"],
            json.dumps(tc["headers"]), json.dumps(tc["query"]), json.dumps(tc["body"]),
            tc["expected_status"], json.dumps(tc["expected_body"]), json.dumps(tc["expected_contains"]),
        ),
    )
    case_ids.append(c.lastrowid)
print(f"Inserted {len(test_cases)} test cases (ids: {case_ids})")

# ── 4. test_run + test_result ─────────────────────────────────────────────────
c.execute(
    """INSERT INTO test_run
       (name, base_url, headers, status, total, passed, failed, errored,
        created_at, completed_at)
       VALUES (?,?,?,?,?,?,?,?,datetime('now','-2 hours'),datetime('now','-1 hour'))""",
    (
        "Sprint 5 Regression", "https://api.example.com",
        json.dumps({"Authorization": "Bearer tok_abc"}),
        "completed", 15, 9, 4, 2,
    ),
)
run_id = c.lastrowid

results = [
    # normal / passed
    (case_ids[0],  "passed", 200, {"token": "tok_abc", "expires_in": 3600}, 142,
     {"result": "passed", "reason": "Status and token field match expectations", "is_bug": False, "severity": None}, None),
    (case_ids[5],  "passed", 201, {"id": 3, "username": "charlie"}, 198,
     {"result": "passed", "reason": "User created successfully with expected fields", "is_bug": False, "severity": None}, None),
    (case_ids[11], "passed", 200, {"items": [], "total": 0}, 88,
     {"result": "passed", "reason": "Product list returned with expected structure", "is_bug": False, "severity": None}, None),
    (case_ids[12], "passed", 200, {"items": [{"id": 101}], "total": 1}, 91,
     {"result": "passed", "reason": "Category filter works correctly", "is_bug": False, "severity": None}, None),
    # param_validation / passed
    (case_ids[1],  "passed", 401, {"error": "Invalid credentials"}, 55,
     {"result": "passed", "reason": "Wrong password correctly rejected with 401", "is_bug": False, "severity": None}, None),
    (case_ids[2],  "passed", 400, {"error": "username is required"}, 48,
     {"result": "passed", "reason": "Empty username returns 400 as expected", "is_bug": False, "severity": None}, None),
    (case_ids[6],  "passed", 400, {"error": "Invalid email format"}, 52,
     {"result": "passed", "reason": "Invalid email format rejected correctly", "is_bug": False, "severity": None}, None),
    # permission / passed
    (case_ids[13], "passed", 401, {"error": "Unauthorized"}, 44,
     {"result": "passed", "reason": "Missing auth token returns 401", "is_bug": False, "severity": None}, None),
    # business / passed
    (case_ids[9],  "passed", 409, {"error": "Username already exists"}, 76,
     {"result": "passed", "reason": "Duplicate username correctly returns 409", "is_bug": False, "severity": None}, None),
    # --- failures / bugs ---
    (case_ids[3],  "failed", 200, {"token": "tok_xyz"}, 61,
     {"result": "failed", "reason": "Expected 401 for non-existent user but got 200 — server may be returning a generic token", "is_bug": True, "severity": "high"}, None),
    (case_ids[7],  "failed", 201, {"id": 4, "username": "eve"}, 185,
     {"result": "failed", "reason": "Expected 401 but API created the user without auth token — missing auth guard", "is_bug": True, "severity": "critical"}, None),
    (case_ids[10], "failed", 201, {"id": 5, "username": "hacker", "role": "admin"}, 203,
     {"result": "failed", "reason": "Admin role was assigned without permission check — privilege escalation vulnerability", "is_bug": True, "severity": "critical"}, None),
    (case_ids[14], "failed", 200, {"items": [], "total": 0}, 77,
     {"result": "failed", "reason": "Expected 400 for page=0 but API silently returns empty — missing input validation", "is_bug": True, "severity": "low"}, None),
    # --- errors (network/timeout) ---
    (case_ids[4],  "error", None, {}, 30001,
     {}, "ConnectionError: HTTPSConnectionPool: Max retries exceeded"),
    (case_ids[8],  "error", None, {}, 30002,
     {}, "ReadTimeout: Request timed out after 30s"),
]

for (case_id, status, actual_status, actual_body, duration_ms, evaluation, error_msg) in results:
    c.execute(
        """INSERT INTO test_result
           (run_id, case_id, status, actual_status, actual_body,
            actual_headers, duration_ms, evaluation, error_message, created_at)
           VALUES (?,?,?,?,?,?,?,?,?,datetime('now','-1 hour'))""",
        (
            run_id, case_id, status, actual_status,
            json.dumps(actual_body),
            json.dumps({"Content-Type": "application/json"}) if actual_status else "{}",
            duration_ms,
            json.dumps(evaluation),
            error_msg,
        ),
    )
print(f"Inserted 1 test run (id={run_id}) with {len(results)} results")

# ── 5. Mark noise captures as filtered ────────────────────────────────────────
c.execute(
    "UPDATE api_capture SET is_filtered=1, filter_reason='noise pattern' WHERE path IN ('/health', '/metrics')"
)

# ── 6. Link captures to schemas ───────────────────────────────────────────────
path_to_schema = {
    ("/api/auth/login", "POST"): schema_ids[0],
    ("/api/users",      "POST"): schema_ids[1],
    ("/api/users",      "GET"):  schema_ids[2],
    ("/api/orders",     "POST"): schema_ids[3],
    ("/api/products",   "GET"):  schema_ids[4],
}
for (path, method), sid in path_to_schema.items():
    c.execute(
        "UPDATE api_capture SET schema_id=? WHERE path=? AND method=?",
        (sid, path, method),
    )

conn.commit()
conn.close()
print("Done. Database seeded successfully.")
