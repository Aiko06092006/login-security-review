"""INTENTIONALLY VULNERABLE login demo. Run only on localhost for training."""
import hashlib
import os
import sqlite3
from flask import Flask, request

app = Flask(__name__)
DATABASE = os.getenv("LOGIN_DB_PATH", "vulnerable.db")
FORM = """
<form method="POST">
  <label>Username <input name="username" autocomplete="username"></label>
  <label>Password <input name="password" type="password" autocomplete="current-password"></label>
  <button type="submit">Login</button>
</form>
"""


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return FORM
    username = request.form.get("username", "")
    password_hash = hashlib.md5(request.form.get("password", "").encode()).hexdigest()
    # VULNERABILITY: SQL is built by concatenating untrusted user input.
    query = (
        "SELECT id, username FROM users WHERE username = '"
        + username
        + "' AND password = '"
        + password_hash
        + "'"
    )
    try:
        with sqlite3.connect(DATABASE) as conn:
            user = conn.execute(query).fetchone()
    except sqlite3.Error:
        return "Database error", 500
    # VULNERABILITY: no throttling or lockout.
    if user:
        return f"Welcome, {user[1]}!"
    return "Invalid credentials", 401


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5001, debug=False)
