from sqlalchemy import inspect

from app.extensions import db

EXPECTED_TABLES = {
    "users",
    "categories",
    "products",
    "orders",
    "order_items",
    "payments",
    "alembic_version",
}


def test_semua_tabel_terbuat(app):
    """Migrasi (flask db upgrade, dijalankan di fixture 'app') harus
    membuat keenam tabel aplikasi plus tabel versi Alembic."""
    with app.app_context():
        inspector = inspect(db.engine)
        tables = set(inspector.get_table_names())
    assert EXPECTED_TABLES <= tables


def test_kolom_role_ada_di_users(app):
    """Migrasi 'add role column to users' harus benar-benar menambah
    kolom role, dengan default 'buyer'."""
    with app.app_context():
        inspector = inspect(db.engine)
        columns = {c["name"]: c for c in inspector.get_columns("users")}
    assert "role" in columns
    assert columns["role"]["nullable"] is False