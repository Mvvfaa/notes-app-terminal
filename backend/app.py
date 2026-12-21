"""Backend API: receives requests from the frontend and talks to the database."""
import os
import socket
import time
from contextlib import contextmanager
from functools import wraps

import psycopg2
from flask import Flask, jsonify, request, session
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "local-dev-key")

DB_CONFIG = {
    "host": os.environ.get("DB_HOST", "db"),
    "port": os.environ.get("DB_PORT", "5432"),
    "dbname": os.environ.get("POSTGRES_DB", "notesdb"),
    "user": os.environ.get("POSTGRES_USER", "notes_user"),
    "password": os.environ.get("POSTGRES_PASSWORD", "notes_pass"),
}
CATEGORIES = ("Work", "Personal", "Study")


@contextmanager
def db_cursor():
    """Open a connection, save the changes, and always close it."""
    conn = psycopg2.connect(**DB_CONFIG)
    try:
        with conn, conn.cursor() as cur:
            yield cur
    finally:
        conn.close()


def create_admin(retries=30, delay=2):
    """Wait for the database, then add the default admin user."""
    for attempt in range(1, retries + 1):
        try:
            with db_cursor() as cur:
                cur.execute(
                    "INSERT INTO users (username, password_hash) VALUES (%s, %s) "
                    "ON CONFLICT (username) DO NOTHING",
                    ("admin", generate_password_hash("admin123")),
                )
            return
        except (psycopg2.OperationalError, psycopg2.errors.UndefinedTable):
            print(f"Database not ready (attempt {attempt}/{retries})")
            time.sleep(delay)
    raise RuntimeError("Could not connect to the database")


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            return jsonify(error="Please log in."), 401
        return view(*args, **kwargs)

    return wrapped


@app.get("/api/health")
def health():
    """Healthy only if the database answers."""
    try:
        with db_cursor() as cur:
            cur.execute("SELECT 1")
    except psycopg2.Error:
        return jsonify(status="error", database="down"), 503
    return jsonify(status="ok", database="up", server=socket.gethostname())


@app.post("/api/login")
def login():
    data = request.get_json(silent=True) or {}
    with db_cursor() as cur:
        cur.execute(
            "SELECT id, password_hash FROM users WHERE username = %s",
            (str(data.get("username", "")).strip(),),
        )
        user = cur.fetchone()
    if not user or not check_password_hash(user[1], str(data.get("password", ""))):
        return jsonify(error="Invalid username or password."), 401
    session.clear()
    session["user_id"] = user[0]
    return jsonify(message="Logged in.")


@app.post("/api/logout")
def logout():
    session.clear()
    return jsonify(message="Logged out.")


@app.get("/api/notes")
@login_required
def list_notes():
    with db_cursor() as cur:
        cur.execute(
            "SELECT id, title, category, content, created_at FROM notes "
            "WHERE user_id = %s ORDER BY created_at DESC, id DESC",
            (session["user_id"],),
        )
        rows = cur.fetchall()
    return jsonify(
        server=socket.gethostname(),
        notes=[
            {
                "id": r[0],
                "title": r[1],
                "category": r[2],
                "content": r[3],
                "created": r[4].strftime("%Y-%m-%d %H:%M"),
            }
            for r in rows
        ],
    )


@app.post("/api/notes")
@login_required
def add_note():
    data = request.get_json(silent=True) or {}
    title = str(data.get("title", "")).strip()
    content = str(data.get("content", "")).strip()
    category = data.get("category", "")
    if not title or not content:
        return jsonify(error="Title and content are required."), 400
    if category not in CATEGORIES:
        return jsonify(error="Choose a valid note category."), 400
    with db_cursor() as cur:
        cur.execute(
            "INSERT INTO notes (user_id, title, category, content) "
            "VALUES (%s, %s, %s, %s) RETURNING id",
            (session["user_id"], title, category, content),
        )
        note_id = cur.fetchone()[0]
    return jsonify(message="Note added successfully.", id=note_id), 201


@app.delete("/api/notes/<int:note_id>")
@login_required
def delete_note(note_id):
    with db_cursor() as cur:
        cur.execute(
            "DELETE FROM notes WHERE id = %s AND user_id = %s",
            (note_id, session["user_id"]),
        )
        deleted = cur.rowcount
    if not deleted:
        return jsonify(error="Note not found."), 404
    return jsonify(message="Note deleted.")


create_admin()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
