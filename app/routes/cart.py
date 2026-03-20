from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from app.db import get_db_connection
from app.models.food_model import get_food_by_id
from app.services.cart_service import add_to_cart, cart_items, cart_count, clear_cart, update_cart_quantities


cart_bp = Blueprint("cart", __name__)


@cart_bp.post("/cart/add/<int:food_id>")
def cart_add(food_id: int):
    conn = get_db_connection()
    food = get_food_by_id(conn, food_id)
    if not food:
        flash("Food not found.", "error")
        return redirect(url_for("site.menu"))
    if not int(food["is_available"]):
        flash("This item is currently unavailable.", "error")
        return redirect(url_for("site.menu"))

    add_to_cart(session, food_id=food_id, quantity=1)
    flash("Added to cart.", "success")
    return redirect(url_for("site.menu"))


@cart_bp.post("/cart/update")
def cart_update():
    # Input names are qty_<food_id>
    updates = {}
    for key, val in request.form.items():
        if not key.startswith("qty_"):
            continue
        fid = key.replace("qty_", "")
        try:
            updates[fid] = int(val)
        except ValueError:
            updates[fid] = 0

    update_cart_quantities(session, updates)
    flash("Cart updated.", "success")
    return redirect(url_for("cart.cart_page"))


@cart_bp.get("/cart")
def cart_page():
    conn = get_db_connection()
    items = cart_items(conn, session.get("cart") or {})
    total = sum(float(it["line_total"]) for it in items) if items else 0.0
    count = cart_count(session.get("cart") or {})
    return render_template("cart/cart.html", items=items, total=total, cart_count=count)


@cart_bp.post("/checkout")
def checkout():
    from app.services.order_service import place_order

    if "user_id" not in session:
        flash("Please login to place an order.", "error")
        return redirect(url_for("auth.login", next=url_for("cart.checkout")))

    delivery_address = (request.form.get("delivery_address") or "").strip()
    if not delivery_address:
        flash("Delivery address is required.", "error")
        return redirect(url_for("orders.checkout"))

    conn = get_db_connection()
    try:
        result = place_order(conn, session=session, delivery_address=delivery_address)
        conn.commit()
    except Exception as e:
        flash(str(e), "error")
        return redirect(url_for("cart.cart_page"))

    return redirect(url_for("orders.confirmation", order_id=result["order_id"]))

