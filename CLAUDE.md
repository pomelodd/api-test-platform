# CLAUDE.md

This file provides guidance to Claude Code when working with code in this repository.

## Overview

LLM-assisted Web API automated testing platform. The workflow:
1. Import raw HTTP traffic captures (JSON)
2. Normalize captures into API schemas (grouped by method+path+host)
3. LLM analyzes schemas (purpose, constraints, risk points)
4. LLM generates test cases per schema (8–15 cases, multiple categories)
5. Execute test cases against a target API (background thread)
6. Review results, optionally with per-result LLM evaluation

## Project Structure

```
api-test-platform/
  backend/          Python/Flask backend
  frontend/         Vue 3 + Element Plus + Vite frontend
  qa-workflow/      Claude Code–driven QA workflow (see qa-workflow/CLAUDE.md)
```

## Backend

**Stack:** Python 3.11+, Flask 3, SQLite (WAL mode), OpenAI SDK
**Package manager:** `uv` — use `uv run` or activate `.venv`

### Run

```bash
cd backend
python app.py        # dev server on port 5000
# or
uv run python app.py
```

### Key files

| Path | Purpose |
|------|---------|
| `app.py` | Flask app factory, blueprint registration |
| `config.py` | Config class (SECRET_KEY, DATABASE_PATH) |
| `database.py` | SQLite init, `get_db()`, schema DDL |
| `models/` | Data-access layer; each module has `row_to_dict` that parses JSON fields |
| `routes/` | Flask blueprints — one per resource |
| `services/llm_service.py` | LLM calls (analyze_api, generate_test_cases, evaluate_result) |
| `services/normalizer.py` | Groups captures into schemas, noise filtering, schema merging |
| `services/executor.py` | Background-thread test runner |
| `seed.py` | One-shot script to populate DB with realistic sample data for UI preview |

### LLM settings

Stored in `backend/settings.json` (not committed). Supports any OpenAI-compatible API.
Fields: `api_key`, `base_url`, `model`

### Database tables

`api_capture` → `api_schema` → `test_case` → `test_result` (via `test_run`)

All JSON columns stored as TEXT; parsed in model helpers.

## Frontend

**Stack:** Vue 3, Vue Router 4, Element Plus 2, Axios, Vite 5
**Package manager:** npm

### Run

```bash
cd frontend
npm run dev          # dev server (proxies /api → localhost:5000)
npm run build        # production build
```

### Key files

| Path | Purpose |
|------|---------|
| `src/main.js` | App entry, Element Plus + icons global registration |
| `src/router/index.js` | 6 routes (dashboard, captures, schemas, test-cases, test-runs, settings) |
| `src/api/index.js` | Axios client (baseURL='/api'), all API calls |
| `src/components/AppLayout.vue` | Sidebar nav + router-view shell |
| `src/views/` | One `.vue` file per page |

## REST API

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/captures` | List captures (paginated) |
| POST | `/api/captures/import` | Import JSON array of captures |
| POST | `/api/captures/normalize` | Group into schemas |
| DELETE | `/api/captures/clear` | Delete all captures |
| GET | `/api/schemas` | List schemas |
| POST | `/api/schemas/:id/analyze` | LLM analyze one schema |
| POST | `/api/schemas/:id/generate-cases` | LLM generate test cases |
| POST | `/api/schemas/analyze-all` | Analyze all unanalyzed schemas |
| GET | `/api/test-cases` | List cases (filter by schema_id, category) |
| PUT | `/api/test-cases/:id` | Update case |
| DELETE | `/api/test-cases/:id` | Delete case |
| POST | `/api/test-cases/batch-delete` | Batch delete `{ids:[]}` |
| GET | `/api/test-runs` | List runs |
| POST | `/api/test-runs` | Create and start a run |
| GET | `/api/test-runs/:id` | Run detail with results |
| DELETE | `/api/test-runs/:id` | Delete run |
| GET | `/api/dashboard/stats` | Summary counts + last run |
| GET/POST | `/api/settings` | LLM config |
| POST | `/api/settings/test-connection` | Ping LLM |

## QA Workflow (`qa-workflow/`)

A Claude Code–driven end-to-end testing workflow that wraps the API test platform.
Full spec lives in `qa-workflow/CLAUDE.md`; brief summary below.

### Slash commands (run inside `qa-workflow/`)

| Command | Purpose |
|---------|---------|
| `/qa-workflow` | Backend API full test workflow (5 phases) |
| `/qa-workflow-frontend` | Frontend UI automation workflow (5 phases) |

### Usage

1. Drop requirement docs into the matching requirements folder
2. Run the corresponding slash command from `qa-workflow/`

### Directory layout

```
qa-workflow/
  backend/
    requirements/   ← requirement docs (PDF / MD)
    test-reports/   ← generated reports (requirement-review, code-review, test-cases, test-result)
  frontend/
    requirements/   ← frontend requirement docs
    test-reports/   ← frontend test reports
  scripts/
    prepare_cache.py          ← inject cache data for test setup
    hook_requirements_notify.py
  .claude/commands/           ← slash command definitions
```

### Workflow phases (backend `/qa-workflow`)

1. **Requirement review** — parse docs, extract APIs, flag ambiguities → `test-reports/requirement-review.md`
2. **Code review** — trace routes → services → models, check auth/cache/validation → `test-reports/code-review.md`
3. **Test case design** — design & import cases into the platform via REST API → `test-reports/test-cases.md`
4. **Data setup** — create DB records; inject cache via `python scripts/prepare_cache.py --key K --value V --ttl 3600`
5. **Execute & diagnose** — create test run, poll until complete, auto-diagnose failures → `test-reports/test-result.md`

Frontend workflow mirrors phases 1–5 using `browser-automation` skill for UI testing.

### Notes

- Backend base URL **must** be `http://127.0.0.1:5000` (not `localhost`) on Windows — IPv6 resolution issue
- Frontend dev server must be started manually: `cd frontend && npm run dev`

## Capture JSON format

```json
[
  {
    "method": "POST",
    "url": "https://api.example.com/users",
    "path": "/users",
    "host": "https://api.example.com",
    "headers": {},
    "query": {},
    "body": {"name": "Alice"},
    "response": {
      "status": 201,
      "body": {"id": 1, "name": "Alice"}
    },
    "page": "registration",
    "user_action": "submit form",
    "timestamp": "2026-03-06T10:00:00Z"
  }
]
```
