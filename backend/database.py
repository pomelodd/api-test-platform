import sqlite3
from flask import g, current_app


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(
            current_app.config["DATABASE_PATH"],
            detect_types=sqlite3.PARSE_DECLTYPES,
        )
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA journal_mode=WAL")
        g.db.execute("PRAGMA foreign_keys=ON")
    return g.db


def close_db(e=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db(app):
    with app.app_context():
        db = get_db()
        db.executescript("""
            CREATE TABLE IF NOT EXISTS api_capture (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                method TEXT NOT NULL,
                url TEXT NOT NULL,
                path TEXT NOT NULL,
                host TEXT NOT NULL,
                headers TEXT DEFAULT '{}',
                query TEXT DEFAULT '{}',
                body TEXT DEFAULT '{}',
                response_status INTEGER,
                response_body TEXT DEFAULT '{}',
                page TEXT,
                user_action TEXT,
                timestamp TEXT,
                is_filtered INTEGER DEFAULT 0,
                filter_reason TEXT,
                schema_id INTEGER REFERENCES api_schema(id),
                created_at TEXT DEFAULT (datetime('now'))
            );

            CREATE TABLE IF NOT EXISTS api_schema (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                method TEXT NOT NULL,
                path TEXT NOT NULL,
                host TEXT NOT NULL,
                params_schema TEXT DEFAULT '{}',
                query_schema TEXT DEFAULT '{}',
                response_schema TEXT DEFAULT '{}',
                sample_count INTEGER DEFAULT 0,
                analysis TEXT DEFAULT '{}',
                status TEXT DEFAULT 'captured',
                created_at TEXT DEFAULT (datetime('now')),
                updated_at TEXT DEFAULT (datetime('now'))
            );

            CREATE TABLE IF NOT EXISTS test_case (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                schema_id INTEGER NOT NULL REFERENCES api_schema(id) ON DELETE CASCADE,
                name TEXT NOT NULL,
                category TEXT DEFAULT 'normal',
                description TEXT,
                method TEXT NOT NULL,
                path TEXT NOT NULL,
                headers TEXT DEFAULT '{}',
                query TEXT DEFAULT '{}',
                body TEXT DEFAULT '{}',
                expected_status INTEGER DEFAULT 200,
                expected_body TEXT DEFAULT '{}',
                expected_contains TEXT DEFAULT '[]',
                enabled INTEGER DEFAULT 1,
                created_at TEXT DEFAULT (datetime('now'))
            );

            CREATE TABLE IF NOT EXISTS test_run (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                base_url TEXT NOT NULL,
                headers TEXT DEFAULT '{}',
                status TEXT DEFAULT 'pending',
                total INTEGER DEFAULT 0,
                passed INTEGER DEFAULT 0,
                failed INTEGER DEFAULT 0,
                errored INTEGER DEFAULT 0,
                created_at TEXT DEFAULT (datetime('now')),
                completed_at TEXT
            );

            CREATE TABLE IF NOT EXISTS test_result (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id INTEGER NOT NULL REFERENCES test_run(id) ON DELETE CASCADE,
                case_id INTEGER NOT NULL REFERENCES test_case(id) ON DELETE CASCADE,
                status TEXT DEFAULT 'error',
                actual_status INTEGER,
                actual_body TEXT DEFAULT '{}',
                actual_headers TEXT DEFAULT '{}',
                duration_ms INTEGER,
                evaluation TEXT DEFAULT '{}',
                error_message TEXT,
                created_at TEXT DEFAULT (datetime('now'))
            );
        """)
        db.commit()
    app.teardown_appcontext(close_db)
