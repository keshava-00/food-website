import sqlite3
from typing import Optional


def get_user_by_email(conn: sqlite3.Connection, email: str):
    cur = conn.execute("SELECT * FROM users WHERE email = ? LIMIT 1;", (email,))
    return cur.fetchone()


def get_user_by_id(conn: sqlite3.Connection, user_id: int):
    cur = conn.execute("SELECT * FROM users WHERE id = ? LIMIT 1;", (user_id,))
    return cur.fetchone()


def create_user(
    conn: sqlite3.Connection,
    name: str,
    email: str,
    phone: str,
    password_hash: str,
    role: str = "user",
):
    cur = conn.execute(
        """
        INSERT INTO users (name, email, phone, password_hash, role)
        VALUES (?, ?, ?, ?, ?);
        """,
        (name, email, phone, password_hash, role),
    )
    return cur.lastrowid


def set_user_password(
    conn: sqlite3.Connection,
    user_id: int,
    password_hash: str,
):
    conn.execute(
        """
        UPDATE users
        SET password_hash = ?
        WHERE id = ?;
        """,
        (password_hash, user_id),
    )

