import os
import time

import pymysql
from flask import Flask, redirect, render_template_string, request

app = Flask(__name__)

PAGE = """<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8"><title>Notes App - FA23-BSE-129</title></head>
<body style="font-family:sans-serif;text-align:center;margin-top:50px">
  <h1 id="heading">Notes App - Saira Ahmed - FA23-BSE-129</h1>
  <form method="post" action="/add">
    <input id="note" name="note" type="text" placeholder="Write a note">
    <button id="add-btn" type="submit">Add</button>
  </form>
  <ul id="notes" style="list-style:none;padding:0">
    {% for n in notes %}<li class="note-item">{{ n }}</li>{% endfor %}
  </ul>
</body>
</html>"""


def get_conn():
    return pymysql.connect(
        host=os.environ.get("DB_HOST", "notes-db"),
        user=os.environ.get("DB_USER", "appuser"),
        password=os.environ.get("DB_PASSWORD", "apppass"),
        database=os.environ.get("DB_NAME", "notesdb"),
        autocommit=True,
    )


def init_db():
    for _ in range(40):
        try:
            conn = get_conn()
            with conn.cursor() as cur:
                cur.execute(
                    "CREATE TABLE IF NOT EXISTS notes ("
                    "id INT AUTO_INCREMENT PRIMARY KEY, "
                    "text VARCHAR(255) NOT NULL)"
                )
            conn.close()
            return
        except Exception:
            time.sleep(2)
    raise RuntimeError("Database not reachable")


@app.route("/")
def index():
    conn = get_conn()
    with conn.cursor() as cur:
        cur.execute("SELECT text FROM notes ORDER BY id DESC")
        rows = cur.fetchall()
    conn.close()
    return render_template_string(PAGE, notes=[r[0] for r in rows])


@app.route("/add", methods=["POST"])
def add():
    text = request.form.get("note", "").strip()
    if text:
        conn = get_conn()
        with conn.cursor() as cur:
            cur.execute("INSERT INTO notes (text) VALUES (%s)", (text,))
        conn.close()
    return redirect("/")


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)
