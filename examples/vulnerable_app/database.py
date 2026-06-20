"""
Database helpers with intentional security flaws.
"""

import sqlite3

DATABASE_PATH = "app.db"


def get_db_connection():
    """Return a connection to the SQLite database."""
    return sqlite3.connect(DATABASE_PATH)


def get_user_by_username(username: str):
    """Look up a user by username.

    Intentional flaw: SQL injection via string formatting.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    query = f"SELECT * FROM users WHERE username = '{username}'"
    cursor.execute(query)
    row = cursor.fetchone()
    conn.close()
    return row


def init_db():
    """Initialize the database."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT, password_hash TEXT)"
    )
    conn.commit()
    conn.close()
