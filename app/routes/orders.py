from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError

from ..extensions import db
from ..models import Order, Product, User, order_items
from ..validation import validate_order_create, validate_order_update

orders_bp = Blueprint("orders", __name__)


def _order_items_detail(order_id):
    """Ambil baris order_items untuk satu order, beserta nama produknya."""
    rows = db.session.execute(
        db.select(
            order_items.c.id,
            order_items.c.product_id,
            Product.name.label("product_name"),
            order_items.c.quantity,
            order_items.c.price,
        )
        .join(Product, Product.id == order_items.c.product_id)
        .where(order_items.c.order_id == order_id)
        .order_by(order_items.c.id)
    ).all()
    return [
        {
            "id": row.id,
            "product_id": row.product_id,
            "product_name": row.product_name,
            "quantity": row.quantity,
            "price": float(row.price),
        }
        for row in rows
    ]


def _aggregate_quantities(items):
    """Jumlahkan quantity per product_id dari item request.

    Mengembalikan dict {product_id: total_quantity}."""
    totals = {}
    for item in items:
        pid = item["product_id"]
        totals[pid] = totals.get(pid, 0) + item["quantity"]
    return totals


@orders_bp.post("/orders")
def create_order():
    """Tidak ada session/token (lihat catatan 'logged-in user' di soal):
    client cukup mengirim user_id di body, sama seperti pola endpoint lain."""
    cleaned, error, status = validate_order_create(request.get_json(silent=True))
    if error:
        return jsonify(error=error), status

    if db.session.get(User, cleaned["user_id"]) is None:
        return jsonify(error="user_id tidak ditemukan"), 422

    products_by_id = {}
    for item in cleaned["items"]:
        product = db.session.get(Product, item["product_id"])
        if product is None:
            return jsonify(error=f"product_id {item['product_id']} tidak ditemukan"), 422
        products_by_id[item["product_id"]] = product

    requested = _aggregate_quantities(cleaned["items"])
    for product_id in sorted(requested):
        available = products_by_id[product_id].stock
        if requested[product_id] > available:
            return jsonify(
                error=(
                    f"Stok produk {product_id} tidak mencukupi: "
                    f"tersedia {available}, diminta {requested[product_id]}"
                )
            ), 422

    total = sum(
        products_by_id[item["product_id"]].price * item["quantity"]
        for item in cleaned["items"]
    )

    order = Order(user_id=cleaned["user_id"], total=total, status="pending")
    db.session.add(order)
    db.session.flush()  # supaya order.id terisi sebelum insert order_items

    db.session.execute(
        order_items.insert(),
        [
            {
                "order_id": order.id,
                "product_id": item["product_id"],
                "quantity": item["quantity"],
                "price": products_by_id[item["product_id"]].price,
            }
            for item in cleaned["items"]
        ],
    )

    # Kurangi stok secara atomik; urut product_id menaik agar tidak deadlock.
    for product_id in sorted(requested):
        qty = requested[product_id]
        result_proxy = db.session.execute(
            db.update(Product)
            .where(Product.id == product_id, Product.stock >= qty)
            .values(stock=Product.stock - qty)
        )
        if result_proxy.rowcount != 1:
            db.session.rollback()
            current = db.session.get(Product, product_id)
            available = current.stock if current is not None else 0
            return jsonify(
                error=(
                    f"Stok produk {product_id} tidak mencukupi: "
                    f"tersedia {available}, diminta {qty}"
                )
            ), 422

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(error="Gagal membuat order"), 422

    result = order.to_dict()
    result["items"] = _order_items_detail(order.id)
    return jsonify(result), 201


@orders_bp.get("/orders")
def list_orders():
    """Tanpa session/token: client mengirim ?user_id=<id> untuk menentukan
    order milik siapa yang ditampilkan."""
    user_id = request.args.get("user_id", type=int)
    if user_id is None:
        return jsonify(error="user_id wajib diisi sebagai query param"), 400
    if db.session.get(User, user_id) is None:
        return jsonify(error="user_id tidak ditemukan"), 404

    orders = db.session.execute(
        db.select(Order).where(Order.user_id == user_id).order_by(Order.id.desc())
    ).scalars().all()
    return jsonify([o.to_dict() for o in orders])


@orders_bp.get("/orders/<int:order_id>")
def get_order(order_id):
    order = db.session.get(Order, order_id)
    if order is None:
        return jsonify(error="Order tidak ditemukan"), 404

    result = order.to_dict()
    result["items"] = _order_items_detail(order.id)
    return jsonify(result)


@orders_bp.delete("/orders/<int:order_id>")
def delete_order(order_id):
    order = db.session.get(Order, order_id)
    if order is None:
        return jsonify(error="Order tidak ditemukan"), 404

    try:
        db.session.delete(order)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(error="Order masih memiliki payment dan tidak bisa dihapus"), 409

    return jsonify(message="Order dihapus"), 200

@orders_bp.put("/orders/<int:order_id>")
def update_order(order_id):
    order = db.session.get(Order, order_id)
    if order is None:
        return jsonify(error="Order tidak ditemukan"), 404

    cleaned, error, status = validate_order_update(request.get_json(silent=True))
    if error:
        return jsonify(error=error), status

    order.status = cleaned["status"]

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(error="Gagal memperbarui order"), 422

    result = order.to_dict()
    result["items"] = _order_items_detail(order.id)
    return jsonify(result), 200