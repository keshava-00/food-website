import sqlite3
from flask import Blueprint, redirect, render_template, request, session, url_for

from app.db import get_db_connection
from app.models.food_model import list_distinct_categories, list_foods
from app.services.cart_service import cart_count


site_bp = Blueprint("site", __name__)


@site_bp.get("/")
def home():
    conn = get_db_connection()
    # Show a small featured set.
    foods_rows = list_foods(conn, is_available=True)
    foods = [dict(r) for r in foods_rows]
    featured = foods[:9]
    categories = list_distinct_categories(conn)
    return render_template("home.html", featured=featured, categories=categories)


@site_bp.get("/menu")
def menu():
    conn = get_db_connection()
    filter_type = request.args.get("type", "all").lower()
    selected_category = request.args.get("category")
    q = (request.args.get("q") or "").strip()

    is_veg = None
    if filter_type == "veg":
        is_veg = True
    elif filter_type == "nonveg":
        is_veg = False

    foods_rows = list_foods(
        conn,
        is_available=True,
        is_veg=is_veg,
        category=selected_category,
        search=q or None,
    )
    foods = [dict(r) for r in foods_rows]
    categories = list_distinct_categories(conn)

    return render_template(
        "menu.html",
        foods=foods,
        categories=categories,
        selected_category=selected_category,
        filter_type=filter_type,
        q=q,
        cart_items_count=cart_count(session.get("cart") or {}),
    )


@site_bp.get("/about")
def about():
    return render_template("about.html")


@site_bp.get("/contact")
def contact():
    return render_template("contact.html")

