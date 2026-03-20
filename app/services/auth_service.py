import sqlite3
from typing import Optional, Tuple

from werkzeug.security import check_password_hash, generate_password_hash

from app.models.user_model import create_user, get_user_by_email, get_user_by_id


def hash_password(password: str) -> str:
    return generate_password_hash(password)


def signup(
    conn: sqlite3.Connection,
    name: str,
    email: str,
    phone: str,
    password: str,
) -> Tuple[bool, str]:
    existing = get_user_by_email(conn, email)
    if existing:
        return False, "Email already exists."

    pw_hash = hash_password(password)
    create_user(conn, name=name, email=email, phone=phone, password_hash=pw_hash, role="user")
    return True, "Account created. Please login."


def login(
    conn: sqlite3.Connection,
    email: str,
    password: str,
):
    user = get_user_by_email(conn, email)
    if not user:
        return None, "Invalid email or password."

    if not check_password_hash(user["password_hash"], password):
        return None, "Invalid email or password."

    return user, "Login successful."


def get_user(conn: sqlite3.Connection, user_id: int):
    return get_user_by_id(conn, user_id)


def verify_admin(user) -> bool:
    return bool(user) and str(user["role"]) == "admin"

