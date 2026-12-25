import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest
from flask_migrate import upgrade
from werkzeug.security import generate_password_hash

from app import create_app
from app.extensions import db
from config import TestConfig

TABLES_TO_CLEAN = (
    "payments",
    "order_items",
    "orders",
    "products",
    "categories",
    "users",
)



@pytest.fixture(scope="session")
def app():
    flask_app = create_app(TestConfig)

    # Jalankan migration sebelum testing dimulai
    with flask_app.app_context():
        upgrade()
        db.session.remove()

    # Yield di luar app_context
    yield flask_app

    # Cleanup setelah semua test selesai
    with flask_app.app_context():
        db.session.remove()
        db.engine.dispose()


@pytest.fixture(autouse=True)
def clean_database(app):
    with app.app_context():
        db.session.remove()
        with db.engine.connect().execution_options(isolation_level="AUTOCOMMIT") as conn:
            conn.execute(
                db.text(f"TRUNCATE {', '.join(TABLES_TO_CLEAN)} RESTART IDENTITY CASCADE")
            )
    yield
    with app.app_context():
        db.session.remove()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def seed(app):
    from app.models import Category, Product, User

    with app.app_context():
        category = Category(name="Elektronik")
        user = User(
            username="budi",
            email="budi@revoshop.test",
            password_hash=generate_password_hash("rahasia123"),
        )
        db.session.add_all([category, user])
        db.session.flush()

        product = Product(
            category_id=category.id,
            seller_id=user.id,
            name="Earphone Bluetooth",
            price=250000,
            stock=10,
        )
        db.session.add(product)
        db.session.commit()

        data = {
            "category_id": category.id,
            "user_id": user.id,
            "username": user.username,
            "product_id": product.id,
        }
        db.session.remove()
        return data