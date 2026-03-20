from flask import Blueprint, flash, redirect, render_template, session, url_for

from app.db import get_db_connection
from app.models.order_model import get_order_with_items
from app.models.user_model import get_user_by_id
from app.services.cart_service import cart_items, cart_total


orders_bp = Blueprint("orders", __name__)


@orders_bp.get("/orders/checkout")
def checkout():
    if "user_id" not in session:
        flash("Please login to checkout.", "error")
        return redirect(url_for("auth.login", next=url_for("orders.checkout")))

    conn = get_db_connection()
    user = get_user_by_id(conn, int(session["user_id"]))
    items = cart_items(conn, session.get("cart") or {})
    total = cart_total(items)
    return render_template("orders/checkout.html", user=user, items=items, total=total)


@orders_bp.get("/orders/confirmation/<int:order_id>")
def confirmation(order_id: int):
    conn = get_db_connection()
    order, items = get_order_with_items(conn, order_id)
    if not order:
        flash("Order not found.", "error")
        return redirect(url_for("site.menu"))

    # Basic access control: user can only view their own order.
    if session.get("role") != "admin" and "user_id" in session:
        if int(order["user_id"] or 0) != int(session["user_id"]):
            flash("You are not allowed to view this order.", "error")
            return redirect(url_for("site.menu"))

    return render_template("orders/confirmation.html", order=order, items=items)

