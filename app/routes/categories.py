from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError

from ..extensions import db
from ..models import Category, Product
from ..validation import validate_category

categories_bp = Blueprint("categories", __name__)


@categories_bp.get("/categories")
def list_categories():
    categories = db.session.execute(
        db.select(Category).order_by(Category.id)
    ).scalars().all()
    return jsonify([c.to_dict() for c in categories])


@categories_bp.get("/categories/<int:category_id>")
def get_category(category_id):
    category = db.session.get(Category, category_id)
    if category is None:
        return jsonify(error="Kategori tidak ditemukan"), 404
    return jsonify(category.to_dict(include_products=True))


@categories_bp.post("/categories")
def create_category():
    cleaned, error, status = validate_category(request.get_json(silent=True), partial=False)
    if error:
        return jsonify(error=error), status

    existing = db.session.execute(
        db.select(Category).where(Category.name == cleaned["name"])
    ).first()
    if existing:
        return jsonify(error="Nama kategori sudah terdaftar"), 409

    category = Category(name=cleaned["name"])
    db.session.add(category)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(error="Nama kategori sudah terdaftar"), 409

    return jsonify(category.to_dict()), 201


@categories_bp.put("/categories/<int:category_id>")
def update_category(category_id):
    category = db.session.get(Category, category_id)
    if category is None:
        return jsonify(error="Kategori tidak ditemukan"), 404

    cleaned, error, status = validate_category(request.get_json(silent=True), partial=True)
    if error:
        return jsonify(error=error), status

    if "name" in cleaned:
        existing = db.session.execute(
            db.select(Category).where(
                Category.name == cleaned["name"], Category.id != category_id
            )
        ).first()
        if existing:
            return jsonify(error="Nama kategori sudah terdaftar"), 409

    for field, value in cleaned.items():
        setattr(category, field, value)

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(error="Nama kategori sudah terdaftar"), 409

    return jsonify(category.to_dict())


@categories_bp.delete("/categories/<int:category_id>")
def delete_category(category_id):
    category = db.session.get(Category, category_id)
    if category is None:
        return jsonify(error="Kategori tidak ditemukan"), 404

    # Pengaman tambahan (bukan diminta eksplisit di soal): kategori yang
    # masih punya produk tidak dihapus begitu saja, supaya tidak error 500
    # dari foreign key products.category_id.
    product_count = db.session.execute(
        db.select(db.func.count())
        .select_from(Product)
        .where(Product.category_id == category_id)
    ).scalar()
    if product_count:
        return jsonify(error="Kategori masih memiliki produk dan tidak bisa dihapus"), 409

    db.session.delete(category)
    db.session.commit()
    return jsonify(message="Kategori dihapus"), 200