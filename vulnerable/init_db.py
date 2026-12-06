"""Initialize the intentionally vulnerable demo database. Local lab only."""
import hashlib
import sqlite3


def md5(password: str) -> str:
    return hashlib.md5(password.encode("utf-8")).hexdigest()


def initialize_database(db_path: str = "vulnerable.db") -> None:
    with sqlite3.connect(db_path) as conn:
        conn.execute("DROP TABLE IF EXISTS users")
        conn.execute("""
            CREATE TABLE users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                password TEXT NOT NULL
            )
        """)
        conn.executemany(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            [("admin", md5("password")), ("gordonb", md5("abc123"))],
        )


if __name__ == "__main__":
    initialize_database()
    print("Created vulnerable.db with two lab users.")
