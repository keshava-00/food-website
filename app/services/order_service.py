import sqlite3
from typing import Any, Dict, List, Optional

from app.models.order_model import create_order
from app.models.user_model import get_user_by_id
from app.services.cart_service import cart_items, cart_total, clear_cart


def place_order(
    conn: sqlite3.Connection,
    session,
    delivery_address: str,
) -> Dict[str, Any]:
    cart = session.get("cart") or {}
    if not cart:
        raise ValueError("Your cart is empty.")

    user_id = session.get("user_id")
    if not user_id:
        raise PermissionError("Login required.")

    user = get_user_by_id(conn, int(user_id))
    if not user:
        raise PermissionError("User not found.")

    items = cart_items(conn, cart)
    if not items:
        raise ValueError("No valid items in cart.")

    total_amount = cart_total(items)

    order_items = []
    for it in items:
        order_items.append(
            {
                "food_id": it["food_id"],
                "food_name_snapshot": it["name"],
                "unit_price_snapshot": it["price"],
                "quantity": it["quantity"],
                "line_total": it["line_total"],
            }
        )

    order_id = create_order(
        conn=conn,
        user_id=int(user["id"]),
        customer_name=user["name"],
        customer_email=user["email"],
        customer_phone=user["phone"] or "",
        delivery_address=delivery_address,
        total_amount=total_amount,
        items=order_items,
        status="confirmed",
    )

    clear_cart(session)
    return {"order_id": order_id}

