import sqlite3
from typing import Any, Dict, List, Tuple


def _ensure_cart(session) -> Dict[str, int]:
    cart = session.get("cart")
    if not isinstance(cart, dict):
        session["cart"] = {}
        cart = session["cart"]
    return cart


def get_cart(session) -> Dict[str, int]:
    return _ensure_cart(session)


def add_to_cart(session, food_id: int, quantity: int = 1) -> None:
    cart = _ensure_cart(session)
    key = str(food_id)
    cart[key] = int(cart.get(key, 0)) + int(quantity)
    if cart[key] <= 0:
        cart.pop(key, None)


def update_cart_quantities(session, updates: Dict[str, int]) -> None:
    cart = _ensure_cart(session)
    for k, v in updates.items():
        key = str(k)
        qty = int(v)
        if qty <= 0:
            cart.pop(key, None)
        else:
            cart[key] = qty


def clear_cart(session) -> None:
    session["cart"] = {}


def cart_items(conn: sqlite3.Connection, session_cart: Dict[str, int]) -> List[Dict[str, Any]]:
    """
    Returns detailed cart items:
    [
      {'food_id', 'name', 'price', 'quantity', 'line_total', 'is_veg', 'is_available'}
    ]
    """
    if not session_cart:
        return []

    ids = [int(fid) for fid in session_cart.keys()]
    placeholders = ",".join("?" for _ in ids)
    cur = conn.execute(f"SELECT * FROM foods WHERE id IN ({placeholders});", tuple(ids))
    foods = {row["id"]: row for row in cur.fetchall()}

    items: List[Dict[str, Any]] = []
    for fid_str, qty in session_cart.items():
        fid = int(fid_str)
        food = foods.get(fid)
        if not food:
            continue
        qty_i = int(qty)
        line_total = float(food["price"]) * qty_i
        items.append(
            {
                "food_id": fid,
                "name": food["name"],
                "price": float(food["price"]),
                "quantity": qty_i,
                "line_total": line_total,
                "is_veg": bool(food["is_veg"]),
                "is_available": bool(food["is_available"]),
            }
        )
    return items


def cart_count(session_cart: Dict[str, int]) -> int:
    return sum(int(q) for q in session_cart.values()) if session_cart else 0


def cart_total(items: List[Dict[str, Any]]) -> float:
    return sum(float(it["line_total"]) for it in items) if items else 0.0

