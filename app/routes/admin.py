from functools import wraps

from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from app.db import get_db_connection
from app.models.food_model import delete_food, get_food_by_id, list_foods
from app.services.auth_service import login as auth_login, verify_admin
from app.models.food_model import create_food, update_food, list_distinct_categories


admin_bp = Blueprint("admin", __name__)


def admin_required(view_fn):
    @wraps(view_fn)
    def wrapper(*args, **kwargs):
        role = session.get("role")
        if role != "admin":
            flash("Admin access required.", "error")
            return redirect(url_for("admin.login"))
        return view_fn(*args, **kwargs)

    return wrapper


@admin_bp.route("/admin/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""

        conn = get_db_connection()
        user, msg = auth_login(conn, email=email, password=password)
        if not user or not verify_admin(user):
            flash("Invalid admin credentials.", "error")
            return redirect(url_for("admin.login"))

        session["user_id"] = int(user["id"])
        session["role"] = "admin"
        flash("Welcome, Admin!", "success")
        return redirect(url_for("admin.dashboard"))

    return render_template("admin/login.html")


@admin_bp.route("/admin")
@admin_required
def dashboard():
    conn = get_db_connection()
    foods = list_foods(conn, is_available=None)
    categories = list_distinct_categories(conn)
    return render_template("admin/dashboard.html", foods=foods, categories=categories)


@admin_bp.route("/admin/foods/new", methods=["GET", "POST"])
@admin_required
def food_new():
    if request.method == "POST":
        name = (request.form.get("name") or "").strip()
        description = (request.form.get("description") or "").strip()
        price = (request.form.get("price") or "").strip()
        category = (request.form.get("category") or "").strip()
        is_veg = request.form.get("is_veg") == "on"
        is_available = request.form.get("is_available") == "on"

        try:
            price_f = float(price)
        except ValueError:
            flash("Price must be a number.", "error")
            return redirect(url_for("admin.food_new"))

        if not name or not category:
            flash("Name and category are required.", "error")
            return redirect(url_for("admin.food_new"))

        conn = get_db_connection()
        create_food(
            conn=conn,
            name=name,
            description=description,
            price=price_f,
            is_veg=is_veg,
            category=category,
            is_available=is_available,
        )
        conn.commit()
        flash("Food item added.", "success")
        return redirect(url_for("admin.dashboard"))

    return render_template("admin/foods_form.html", food=None, categories=list_distinct_categories(get_db_connection()))


@admin_bp.route("/admin/foods/<int:food_id>/edit", methods=["GET", "POST"])
@admin_required
def food_edit(food_id: int):
    conn = get_db_connection()
    food = get_food_by_id(conn, food_id)
    if not food:
        flash("Food not found.", "error")
        return redirect(url_for("admin.dashboard"))

    if request.method == "POST":
        name = (request.form.get("name") or "").strip()
        description = (request.form.get("description") or "").strip()
        price = (request.form.get("price") or "").strip()
        category = (request.form.get("category") or "").strip()
        is_veg = request.form.get("is_veg") == "on"
        is_available = request.form.get("is_available") == "on"

        try:
            price_f = float(price)
        except ValueError:
            flash("Price must be a number.", "error")
            return redirect(url_for("admin.food_edit", food_id=food_id))

        if not name or not category:
            flash("Name and category are required.", "error")
            return redirect(url_for("admin.food_edit", food_id=food_id))

        update_food(
            conn=conn,
            food_id=food_id,
            name=name,
            description=description,
            price=price_f,
            is_veg=is_veg,
            category=category,
            is_available=is_available,
        )
        conn.commit()
        flash("Food item updated.", "success")
        return redirect(url_for("admin.dashboard"))

    categories = list_distinct_categories(conn)
    return render_template("admin/foods_form.html", food=food, categories=categories)


@admin_bp.route("/admin/foods/<int:food_id>/delete", methods=["POST"])
@admin_required
def food_delete(food_id: int):
    conn = get_db_connection()
    delete_food(conn, food_id)
    conn.commit()
    flash("Food item deleted.", "success")
    return redirect(url_for("admin.dashboard"))

