import os

from flask import Flask, session as flask_session

from app.models.user_model import get_user_by_id
from app.services.cart_service import cart_count

from app.db import close_db_connection, init_db
from app.routes.site import site_bp
from app.routes.auth import auth_bp
from app.routes.cart import cart_bp
from app.routes.orders import orders_bp
from app.routes.admin import admin_bp


def create_app() -> Flask:
    app = Flask(__name__, template_folder="templates", static_folder="static")

    # "Wow" theme and sessions need a stable secret key.
    secret_key = os.environ.get("SECRET_KEY") or "dev-only-change-me"
    app.secret_key = secret_key

    # SQLite init on startup (creates tables + seeds data if needed).
    init_db()

    app.register_blueprint(site_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(cart_bp)
    app.register_blueprint(orders_bp)
    app.register_blueprint(admin_bp)

    app.teardown_appcontext(close_db_connection)

    @app.context_processor
    def inject_globals():
        user = None
        if flask_session.get("user_id"):
            conn = None
            try:
                from app.db import get_db_connection

                conn = get_db_connection()
                user = get_user_by_id(conn, int(flask_session["user_id"]))
            finally:
                # connection is closed by teardown
                pass

        return {
            "current_user": user,
            "cart_count": cart_count(flask_session.get("cart") or {}),
            "is_admin": str(flask_session.get("role") or "") == "admin",
        }

    return app

