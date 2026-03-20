from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from app.db import get_db_connection
from app.services.auth_service import login as auth_login
from app.services.auth_service import signup as auth_signup


auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        name = (request.form.get("name") or "").strip()
        email = (request.form.get("email") or "").strip().lower()
        phone = (request.form.get("phone") or "").strip()
        password = request.form.get("password") or ""

        if not name or not email or not password:
            flash("Please fill all required fields.", "error")
            return redirect(url_for("auth.signup"))

        conn = get_db_connection()
        ok, msg = auth_signup(conn, name=name, email=email, phone=phone, password=password)
        if ok:
            conn.commit()
            flash(msg, "success")
            return redirect(url_for("auth.login"))

        flash(msg, "error")
        return redirect(url_for("auth.signup"))

    return render_template("auth/signup.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""
        conn = get_db_connection()

        user, msg = auth_login(conn, email=email, password=password)
        if not user:
            flash(msg, "error")
            return redirect(url_for("auth.login"))

        # Session stores the user identity for later requests.
        session["user_id"] = int(user["id"])
        session["role"] = str(user["role"])
        flash(msg, "success")

        next_url = request.args.get("next") or url_for("site.menu")
        return redirect(next_url)

    return render_template("auth/login.html")


@auth_bp.route("/logout", methods=["POST"])
def logout():
    session.pop("user_id", None)
    session.pop("role", None)
    flash("Logged out successfully.", "success")
    return redirect(url_for("site.home"))

