"""
Student Task Manager
Author : Nitin YS
Stack  : Flask + SQLite + vanilla JavaScript
"""

import os
import sqlite3
from datetime import date

from flask import Flask, g, jsonify, render_template, request

app = Flask(__name__)
DATABASE = os.environ.get("DATABASE_PATH", "tasks.db")
AUTHOR = "Nitin YS"


# ---------- Database helpers ----------
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(_error):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    with sqlite3.connect(DATABASE) as db:
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                title     TEXT    NOT NULL,
                subject   TEXT    NOT NULL DEFAULT 'General',
                priority  TEXT    NOT NULL DEFAULT 'Medium',
                due_date  TEXT,
                done      INTEGER NOT NULL DEFAULT 0,
                created   TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


init_db()


# ---------- Pages ----------
@app.route("/")
def home():
    return render_template("index.html", author=AUTHOR)


# ---------- REST API ----------
@app.route("/api/tasks", methods=["GET"])
def list_tasks():
    status = request.args.get("status", "all")
    query = "SELECT * FROM tasks"
    if status == "pending":
        query += " WHERE done = 0"
    elif status == "completed":
        query += " WHERE done = 1"
    query += (
        " ORDER BY done ASC,"
        " CASE priority WHEN 'High' THEN 1 WHEN 'Medium' THEN 2 ELSE 3 END,"
        " due_date IS NULL, due_date ASC, id DESC"
    )
    rows = get_db().execute(query).fetchall()
    return jsonify([dict(r) for r in rows])


@app.route("/api/tasks", methods=["POST"])
def add_task():
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    if not title:
        return jsonify({"error": "Title is required"}), 400

    priority = data.get("priority", "Medium")
    if priority not in ("High", "Medium", "Low"):
        priority = "Medium"

    db = get_db()
    cur = db.execute(
        "INSERT INTO tasks (title, subject, priority, due_date) VALUES (?, ?, ?, ?)",
        (
            title[:120],
            (data.get("subject") or "General").strip()[:40] or "General",
            priority,
            data.get("due_date") or None,
        ),
    )
    db.commit()
    row = db.execute("SELECT * FROM tasks WHERE id = ?", (cur.lastrowid,)).fetchone()
    return jsonify(dict(row)), 201


@app.route("/api/tasks/<int:task_id>/toggle", methods=["PATCH"])
def toggle_task(task_id):
    db = get_db()
    cur = db.execute("UPDATE tasks SET done = 1 - done WHERE id = ?", (task_id,))
    db.commit()
    if cur.rowcount == 0:
        return jsonify({"error": "Task not found"}), 404
    row = db.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    return jsonify(dict(row))


@app.route("/api/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    db = get_db()
    cur = db.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    db.commit()
    if cur.rowcount == 0:
        return jsonify({"error": "Task not found"}), 404
    return jsonify({"deleted": task_id})


@app.route("/api/stats")
def stats():
    db = get_db()
    today = date.today().isoformat()
    total = db.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
    done = db.execute("SELECT COUNT(*) FROM tasks WHERE done = 1").fetchone()[0]
    overdue = db.execute(
        "SELECT COUNT(*) FROM tasks WHERE done = 0 AND due_date IS NOT NULL AND due_date < ?",
        (today,),
    ).fetchone()[0]
    return jsonify(
        {
            "total": total,
            "completed": done,
            "pending": total - done,
            "overdue": overdue,
            "percent": round(done / total * 100) if total else 0,
        }
    )


@app.route("/health")
def health():
    return jsonify({"status": "ok", "author": AUTHOR})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=os.environ.get("FLASK_DEBUG") == "1")
