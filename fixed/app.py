"""Hardened local login demo: parameterized SQL, strong password hashes, rate limit."""
import os
import sqlite3
import time
from collections import defaultdict
from flask import Flask, request
from werkzeug.security import check_password_hash

app = Flask(__name__)
DATABASE = os.getenv("LOGIN_DB_PATH", "fixed.db")
MAX_FAILED_ATTEMPTS = 5
WINDOW_SECONDS = 60
# Demonstration-only in-memory storage. Use Redis/shared storage in production.
failed_attempts = defaultdict(list)
FORM = """
<form method="POST">
  <label>Username <input name="username" autocomplete="username"></label>
  <label>Password <input name="password" type="password" autocomplete="current-password"></label>
  <button type="submit">Login</button>
</form>
"""


def get_user(username: str):
    with sqlite3.connect(DATABASE) as conn:
        # FIX 1: bind parameters keep user input separate from SQL syntax.
        return conn.execute(
            "SELECT id, username, password_hash FROM users WHERE username = ?",
            (username,),
        ).fetchone()


def is_rate_limited(key, now=None) -> bool:
    now = time.time() if now is None else now
    recent = [stamp for stamp in failed_attempts[key] if now - stamp < WINDOW_SECONDS]
    failed_attempts[key] = recent
    return len(recent) >= MAX_FAILED_ATTEMPTS


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return FORM
    username = request.form.get("username", "")
    password = request.form.get("password", "")
    key = (request.remote_addr or "unknown", username)

    # FIX 2: throttle repeated failures for this IP + username pair.
    if is_rate_limited(key):
        return "Too many attempts. Please wait and try again.", 429

    user = get_user(username)
    # FIX 3: verify a salted, adaptive password hash rather than MD5.
    if user and check_password_hash(user[2], password):
        failed_attempts.pop(key, None)
        return f"Welcome, {user[1]}!"

    failed_attempts[key].append(time.time())
    return "Invalid username or password", 401


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
