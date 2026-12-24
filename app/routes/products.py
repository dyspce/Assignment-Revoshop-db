from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError

from ..extensions import db
from ..models import Category, Order, Product, User, order_items
from ..validation import validate_product

products_bp = Blueprint("products", __name__)

# Status order yang dianggap "aktif" (menghalangi penghapusan produk).
# completed dan cancelled dianggap sudah selesai, jadi tidak diblokir.
ACTIVE_ORDER_STATUSES = ("pending", "paid", "shipped")


@products_bp.get("/products")
def list_products():
    products = db.session.execute(
        db.select(Product).order_by(Product.id)
    ).scalars().all()
    return jsonify([p.to_dict() for p in products])


@products_bp.get("/products/<int:product_id>")
def get_product(product_id):
    product = db.session.get(Product, product_id)
    if product is None:
        return jsonify(error="Produk tidak ditemukan"), 404
    return jsonify(product.to_dict())


@products_bp.post("/products")
def create_product():
    cleaned, error, status = validate_product(request.get_json(silent=True), partial=False)
    if error:
        return jsonify(error=error), status

    if db.session.get(Category, cleaned["category_id"]) is None:
        return jsonify(error="category_id tidak ditemukan"), 422
    if db.session.get(User, cleaned["seller_id"]) is None:
        return jsonify(error="seller_id tidak ditemukan"), 422

    product = Product(
        category_id=cleaned["category_id"],
        seller_id=cleaned["seller_id"],
        name=cleaned["name"],
        description=cleaned.get("description"),
        price=cleaned["price"],
        stock=cleaned.get("stock", 0),
    )
    db.session.add(product)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(error="Gagal menyimpan produk"), 422

    return jsonify(product.to_dict()), 201


@products_bp.put("/products/<int:product_id>")
def update_product(product_id):
    product = db.session.get(Product, product_id)
    if product is None:
        return jsonify(error="Produk tidak ditemukan"), 404

    cleaned, error, status = validate_product(request.get_json(silent=True), partial=True)
    if error:
        return jsonify(error=error), status

    if "category_id" in cleaned and db.session.get(Category, cleaned["category_id"]) is None:
        return jsonify(error="category_id tidak ditemukan"), 422
    if "seller_id" in cleaned and db.session.get(User, cleaned["seller_id"]) is None:
        return jsonify(error="seller_id tidak ditemukan"), 422

    for field, value in cleaned.items():
        setattr(product, field, value)

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(error="Gagal memperbarui produk"), 422

    return jsonify(product.to_dict())


@products_bp.delete("/products/<int:product_id>")
def delete_product(product_id):
    product = db.session.get(Product, product_id)
    if product is None:
        return jsonify(error="Produk tidak ditemukan"), 404

    active_count = db.session.execute(
        db.select(db.func.count())
        .select_from(order_items)
        .join(Order, Order.id == order_items.c.order_id)
        .where(
            order_items.c.product_id == product_id,
            Order.status.in_(ACTIVE_ORDER_STATUSES),
        )
    ).scalar()
    if active_count:
        return jsonify(error="Produk masih terkait order aktif dan tidak bisa dihapus"), 409

    try:
        db.session.delete(product)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(error="Produk masih dirujuk order lain dan tidak bisa dihapus"), 409

    return jsonify(message="Produk dihapus"), 200