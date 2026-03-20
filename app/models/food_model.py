import sqlite3
from typing import List, Optional


def get_food_by_id(conn: sqlite3.Connection, food_id: int):
    cur = conn.execute("SELECT * FROM foods WHERE id = ? LIMIT 1;", (food_id,))
    return cur.fetchone()


def list_foods(
    conn: sqlite3.Connection,
    is_available: Optional[bool] = None,
    is_veg: Optional[bool] = None,
    category: Optional[str] = None,
    search: Optional[str] = None,
):
    query = "SELECT * FROM foods"
    where = []
    params = []

    if is_available is not None:
        where.append("is_available = ?")
        params.append(1 if is_available else 0)

    if is_veg is not None:
        where.append("is_veg = ?")
        params.append(1 if is_veg else 0)

    if category:
        where.append("category = ?")
        params.append(category)

    if search:
        # Basic case-insensitive search across name/description/category.
        where.append(
            "(LOWER(name) LIKE ? OR LOWER(description) LIKE ? OR LOWER(category) LIKE ?)"
        )
        s = f"%{search.lower()}%"
        params.extend([s, s, s])

    if where:
        query += " WHERE " + " AND ".join(where)

    query += " ORDER BY category ASC, created_at DESC;"

    cur = conn.execute(query, tuple(params))
    return cur.fetchall()


def list_distinct_categories(conn: sqlite3.Connection):
    cur = conn.execute(
        "SELECT DISTINCT category FROM foods WHERE category IS NOT NULL AND category <> '' ORDER BY category ASC;"
    )
    rows = cur.fetchall()
    return [r["category"] for r in rows]


def create_food(
    conn: sqlite3.Connection,
    name: str,
    description: str,
    price: float,
    is_veg: bool,
    category: str,
    is_available: bool = True,
):
    cur = conn.execute(
        """
        INSERT INTO foods (name, description, price, is_veg, category, is_available)
        VALUES (?, ?, ?, ?, ?, ?);
        """,
        (name, description, price, 1 if is_veg else 0, category, 1 if is_available else 0),
    )
    return cur.lastrowid


def update_food(
    conn: sqlite3.Connection,
    food_id: int,
    name: str,
    description: str,
    price: float,
    is_veg: bool,
    category: str,
    is_available: bool,
):
    conn.execute(
        """
        UPDATE foods
        SET name = ?,
            description = ?,
            price = ?,
            is_veg = ?,
            category = ?,
            is_available = ?,
            updated_at = CURRENT_TIMESTAMP
        WHERE id = ?;
        """,
        (
            name,
            description,
            price,
            1 if is_veg else 0,
            category,
            1 if is_available else 0,
            food_id,
        ),
    )


def delete_food(conn: sqlite3.Connection, food_id: int):
    conn.execute("DELETE FROM foods WHERE id = ?;", (food_id,))

