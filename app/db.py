import os
import sqlite3
from typing import Optional

from flask import g


PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DB_PATH = os.environ.get("DB_PATH") or os.path.join(PROJECT_ROOT, "biterush.db")


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    # Make reads consistent and keep it simple for a demo app.
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def get_db_connection() -> sqlite3.Connection:
    if "db_conn" not in g:
        g.db_conn = _connect()
    return g.db_conn


def close_db_connection(_exc: Optional[BaseException] = None) -> None:
    conn = g.pop("db_conn", None)
    if conn is not None:
        conn.close()


def init_db() -> None:
    """
    Creates tables and seeds initial food/admin data on app startup.
    """
    conn = _connect()
    try:
        cursor = conn.cursor()

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                phone TEXT,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'user',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS foods (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                price REAL NOT NULL,
                is_veg INTEGER NOT NULL,
                category TEXT,
                is_available INTEGER NOT NULL DEFAULT 1,
                image TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            """
        )

        # Backward-compatible schema update: add missing `image` column to existing DB.
        cols = cursor.execute("PRAGMA table_info(foods);").fetchall()
        col_names = {c["name"] for c in cols}
        if "image" not in col_names:
            cursor.execute("ALTER TABLE foods ADD COLUMN image TEXT;")

        cursor.execute("CREATE INDEX IF NOT EXISTS idx_foods_category ON foods(category);")

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                customer_name TEXT NOT NULL,
                customer_email TEXT NOT NULL,
                customer_phone TEXT,
                delivery_address TEXT NOT NULL,
                total_amount REAL NOT NULL,
                status TEXT NOT NULL DEFAULT 'placed',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
            );
            """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS order_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER NOT NULL,
                food_id INTEGER,
                food_name_snapshot TEXT NOT NULL,
                unit_price_snapshot REAL NOT NULL,
                quantity INTEGER NOT NULL,
                line_total REAL NOT NULL,
                FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE
            );
            """
        )
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_order_items_order_id ON order_items(order_id);")

        # Seeds (foods + admin) if needed.
        from app.seed_data import seed_admin_and_foods

        seed_admin_and_foods(conn)

        conn.commit()
    finally:
        conn.close()

