# API Test Platform

An LLM-assisted Web API automated testing platform. Import raw HTTP traffic captures, normalize them into API schemas, use an LLM to analyze and generate test cases, then execute them against a target API.

## Workflow

1. **Import** — upload raw HTTP traffic captures (JSON)
2. **Normalize** — group captures into API schemas by method + path + host
3. **Analyze** — LLM identifies purpose, constraints, and risk points per schema
4. **Generate** — LLM generates 8–15 test cases per schema across multiple categories
5. **Execute** — run test cases against the target API in a background thread
6. **Review** — inspect results, with optional per-result LLM evaluation

## Project Structure

```
api-test-platform/
  backend/        Python/Flask backend (port 5000)
  frontend/       Vue 3 + Element Plus frontend (port 5173)
  qa-workflow/    Claude Code–driven QA workflow
```

## Getting Started

### Prerequisites

- Python 3.11+
- Node.js 18+
- [`uv`](https://github.com/astral-sh/uv) (Python package manager)

### Backend

```bash
cd backend
uv run python app.py
```

The backend starts on `http://127.0.0.1:5000`.

**LLM configuration** — create `backend/settings.json`:

```json
{
  "api_key": "your-api-key",
  "base_url": "https://api.openai.com/v1",
  "model": "gpt-4o"
}
```

Supports any OpenAI-compatible API.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

The frontend starts on `http://localhost:5173` and proxies `/api` requests to the backend.

## Capture JSON Format

POST to `/api/captures/import` with an array of capture objects:

```json
[
  {
    "method": "POST",
    "url": "https://api.example.com/users",
    "path": "/users",
    "host": "https://api.example.com",
    "headers": {},
    "query": {},
    "body": { "name": "Alice" },
    "response": {
      "status": 201,
      "body": { "id": 1, "name": "Alice" }
    },
    "page": "registration",
    "user_action": "submit form",
    "timestamp": "2026-03-06T10:00:00Z"
  }
]
```

## REST API

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/captures` | List captures |
| POST | `/api/captures/import` | Import captures |
| POST | `/api/captures/normalize` | Normalize into schemas |
| DELETE | `/api/captures/clear` | Clear all captures |
| GET | `/api/schemas` | List schemas |
| POST | `/api/schemas/:id/analyze` | LLM analyze a schema |
| POST | `/api/schemas/:id/generate-cases` | Generate test cases |
| POST | `/api/schemas/analyze-all` | Analyze all unanalyzed schemas |
| GET | `/api/test-cases` | List test cases |
| PUT | `/api/test-cases/:id` | Update a test case |
| DELETE | `/api/test-cases/:id` | Delete a test case |
| POST | `/api/test-cases/batch-delete` | Batch delete `{"ids":[]}` |
| GET | `/api/test-runs` | List test runs |
| POST | `/api/test-runs` | Create and start a run |
| GET | `/api/test-runs/:id` | Run detail with results |
| DELETE | `/api/test-runs/:id` | Delete a run |
| GET | `/api/dashboard/stats` | Summary stats |
| GET/POST | `/api/settings` | LLM configuration |
| POST | `/api/settings/test-connection` | Test LLM connection |

## QA Workflow

The `qa-workflow/` directory contains a Claude Code–driven end-to-end testing workflow.

```bash
cd qa-workflow
# Drop requirement docs into backend/requirements/ or frontend/requirements/
# Then run the appropriate slash command in Claude Code:
/qa-workflow           # Backend API testing (5 phases)
/qa-workflow-frontend  # Frontend UI testing (5 phases)
```

See [`qa-workflow/CLAUDE.md`](qa-workflow/CLAUDE.md) for full details.

## Tech Stack

| Layer | Stack |
|-------|-------|
| Backend | Python 3.11, Flask 3, SQLite (WAL), OpenAI SDK |
| Frontend | Vue 3, Vue Router 4, Element Plus 2, Axios, Vite 5 |
| Package managers | `uv` (backend), `npm` (frontend) |
