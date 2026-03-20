import sqlite3
from typing import Any, Dict, List, Optional, Tuple


def create_order(
    conn: sqlite3.Connection,
    user_id: Optional[int],
    customer_name: str,
    customer_email: str,
    customer_phone: str,
    delivery_address: str,
    total_amount: float,
    items: List[Dict[str, Any]],
    status: str = "confirmed",
) -> int:
    """
    items format:
    [
      {
        'food_id': int,
        'food_name_snapshot': str,
        'unit_price_snapshot': float,
        'quantity': int,
        'line_total': float
      },
      ...
    ]
    """
    cur = conn.execute(
        """
        INSERT INTO orders (
            user_id, customer_name, customer_email, customer_phone,
            delivery_address, total_amount, status
        )
        VALUES (?, ?, ?, ?, ?, ?, ?);
        """,
        (
            user_id,
            customer_name,
            customer_email,
            customer_phone,
            delivery_address,
            total_amount,
            status,
        ),
    )
    order_id = cur.lastrowid

    for it in items:
        conn.execute(
            """
            INSERT INTO order_items (
                order_id, food_id, food_name_snapshot,
                unit_price_snapshot, quantity, line_total
            )
            VALUES (?, ?, ?, ?, ?, ?);
            """,
            (
                order_id,
                it["food_id"],
                it["food_name_snapshot"],
                it["unit_price_snapshot"],
                it["quantity"],
                it["line_total"],
            ),
        )

    return order_id


def get_order_with_items(conn: sqlite3.Connection, order_id: int):
    order_cur = conn.execute("SELECT * FROM orders WHERE id = ? LIMIT 1;", (order_id,))
    order = order_cur.fetchone()
    if not order:
        return None, []

    items_cur = conn.execute(
        """
        SELECT *
        FROM order_items
        WHERE order_id = ?
        ORDER BY id ASC;
        """,
        (order_id,),
    )
    items = items_cur.fetchall()
    return order, items

