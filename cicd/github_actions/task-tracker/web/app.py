"""Task Tracker - a small 2-tier web app (Flask + PostgreSQL).

Serves the front end (HTML/JS/CSS) and a JSON API from one process.
Configuration lives in settings.py.
Logs go to stdout.
"""
import logging
import sys
import time
from contextlib import contextmanager

import psycopg2
from flask import Flask, jsonify, render_template, request
from psycopg2.extras import RealDictCursor
from psycopg2.pool import ThreadedConnectionPool

import settings

logging.basicConfig(
    stream=sys.stdout,
    level=settings.LOG_LEVEL,
    format="%(asctime)s %(levelname)s [%(process)d] %(message)s",
)
log = logging.getLogger("task-tracker")

app = Flask(__name__)

DB_CONFIG = settings.DATABASE
DB_CONNECT_RETRIES = settings.DB_CONNECT_RETRIES
DB_CONNECT_DELAY = settings.DB_CONNECT_DELAY

SCHEMA = """
CREATE TABLE IF NOT EXISTS tasks (
    id         SERIAL PRIMARY KEY,
    title      VARCHAR(200) NOT NULL,
    done       BOOLEAN      NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ  NOT NULL DEFAULT now()
);
"""

_pool = None


def init_db():
    """Wait for the database, then create the table if it does not exist."""
    for attempt in range(1, DB_CONNECT_RETRIES + 1):
        try:
            conn = psycopg2.connect(**DB_CONFIG)
            break
        except psycopg2.OperationalError as exc:
            log.warning(
                "Database not ready (attempt %d/%d) at %s:%s - %s",
                attempt, DB_CONNECT_RETRIES,
                DB_CONFIG["host"], DB_CONFIG["port"], str(exc).strip(),
            )
            time.sleep(DB_CONNECT_DELAY)
    else:
        log.error("Giving up: database unreachable at %s:%s",
                  DB_CONFIG["host"], DB_CONFIG["port"])
        raise SystemExit(1)

    try:
        with conn, conn.cursor() as cur:
            # Several gunicorn workers start at once; the lock stops them
            # from creating the table at the same moment.
            cur.execute("SELECT pg_advisory_xact_lock(727001)")
            cur.execute(SCHEMA)
        log.info("Database ready, schema checked")
    finally:
        conn.close()


def get_pool():
    global _pool
    if _pool is None:
        _pool = ThreadedConnectionPool(1, 5, **DB_CONFIG)
    return _pool


@contextmanager
def db_cursor():
    pool = get_pool()
    conn = pool.getconn()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            yield cur
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        pool.putconn(conn)


def serialize(row):
    row = dict(row)
    row["created_at"] = row["created_at"].isoformat()
    return row


@app.errorhandler(psycopg2.Error)
def handle_db_error(exc):
    log.error("Database error: %s", str(exc).strip())
    return jsonify(error="database error"), 500


@app.errorhandler(Exception)
def handle_unexpected(exc):
    if hasattr(exc, "code") and isinstance(exc.code, int):  # HTTP errors
        return jsonify(error=getattr(exc, "description", "error")), exc.code
    log.exception("Unhandled error")
    return jsonify(error="internal server error"), 500


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/health")
def health():
    try:
        with db_cursor() as cur:
            cur.execute("SELECT 1")
        return jsonify(status="ok", database="up")
    except Exception as exc:
        log.error("Health check failed: %s", str(exc).strip())
        return jsonify(status="unhealthy", database="down"), 503


@app.get("/api/tasks")
def list_tasks():
    with db_cursor() as cur:
        cur.execute("SELECT id, title, done, created_at FROM tasks ORDER BY id DESC")
        return jsonify([serialize(r) for r in cur.fetchall()])


@app.post("/api/tasks")
def create_task():
    data = request.get_json(silent=True) or {}
    title = str(data.get("title", "")).strip()
    if not title or len(title) > 200:
        return jsonify(error="title is required (max 200 characters)"), 400
    with db_cursor() as cur:
        cur.execute(
            "INSERT INTO tasks (title) VALUES (%s) "
            "RETURNING id, title, done, created_at",
            (title,),
        )
        task = serialize(cur.fetchone())
    log.info("Task created id=%s", task["id"])
    return jsonify(task), 201


@app.patch("/api/tasks/<int:task_id>")
def update_task(task_id):
    data = request.get_json(silent=True) or {}
    if not isinstance(data.get("done"), bool):
        return jsonify(error="'done' must be true or false"), 400
    with db_cursor() as cur:
        cur.execute(
            "UPDATE tasks SET done = %s WHERE id = %s "
            "RETURNING id, title, done, created_at",
            (data["done"], task_id),
        )
        row = cur.fetchone()
    if row is None:
        return jsonify(error="task not found"), 404
    return jsonify(serialize(row))


@app.delete("/api/tasks/<int:task_id>")
def delete_task(task_id):
    with db_cursor() as cur:
        cur.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
        deleted = cur.rowcount
    if not deleted:
        return jsonify(error="task not found"), 404
    log.info("Task deleted id=%s", task_id)
    return "", 204


init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=settings.PORT)
