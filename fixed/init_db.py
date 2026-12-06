"""Initialize the secured demo database with salted password hashes."""
import sqlite3
from werkzeug.security import generate_password_hash


def initialize_database(db_path: str = "fixed.db") -> None:
    with sqlite3.connect(db_path) as conn:
        conn.execute("DROP TABLE IF EXISTS users")
        conn.execute("""
            CREATE TABLE users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL
            )
        """)
        conn.executemany(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            [
                ("admin", generate_password_hash("password", method="scrypt")),
                ("gordonb", generate_password_hash("abc123", method="scrypt")),
            ],
        )


if __name__ == "__main__":
    initialize_database()
    print("Created fixed.db with two lab users.")
