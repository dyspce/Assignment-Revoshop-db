from flask import Flask, jsonify
from sqlalchemy import text

from config import Config

from .extensions import db, migrate

from .routes.users import users_bp
from .routes.auth import auth_bp


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    migrate.init_app(app, db)

    from . import models  # noqa: F401
    from .routes.products import products_bp
    from .routes.categories import categories_bp
    from .routes.orders import orders_bp
    from .seed import seed_command
    app.cli.add_command(seed_command)

    app.register_blueprint(products_bp)
    app.register_blueprint(categories_bp)
    app.register_blueprint(orders_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(auth_bp)

    @app.get("/health/db")
    def health_db():
        name = db.session.execute(text("SELECT current_database()")).scalar()
        return jsonify(status="connected", database=name)

    return app