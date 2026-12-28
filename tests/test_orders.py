from app.extensions import db
from app.models import Order, Product, order_items


def _get_stock(app, product_id):
    with app.app_context():
        db.session.remove()
        stock = db.session.get(Product, product_id).stock
        db.session.remove()
        return stock


def test_create_order_mengurangi_stok(app, client, seed):
    resp = client.post(
        "/orders",
        json={
            "user_id": seed["user_id"],
            "items": [{"product_id": seed["product_id"], "quantity": 3}],
        },
    )
    assert resp.status_code == 201
    assert _get_stock(app, seed["product_id"]) == 7


def test_create_order_qty_sama_dengan_stok(app, client, seed):
    resp = client.post(
        "/orders",
        json={
            "user_id": seed["user_id"],
            "items": [{"product_id": seed["product_id"], "quantity": 10}],
        },
    )
    assert resp.status_code == 201
    assert _get_stock(app, seed["product_id"]) == 0


def test_create_order_berhasil(client, seed):
    resp = client.post(
        "/orders",
        json={
            "user_id": seed["user_id"],
            "items": [{"product_id": seed["product_id"], "quantity": 2}],
        },
    )
    assert resp.status_code == 201
    data = resp.get_json()
    assert data["total"] == 500000.0
    assert len(data["items"]) == 1
    assert data["items"][0]["product_name"] == "Earphone Bluetooth"


def test_create_order_user_tidak_ada(client, seed):
    resp = client.post(
        "/orders",
        json={"user_id": 999, "items": [{"product_id": seed["product_id"], "quantity": 1}]},
    )
    assert resp.status_code == 422


def test_create_order_product_tidak_ada(client, seed):
    resp = client.post(
        "/orders",
        json={"user_id": seed["user_id"], "items": [{"product_id": 999, "quantity": 1}]},
    )
    assert resp.status_code == 422


def test_create_order_items_kosong(client, seed):
    resp = client.post("/orders", json={"user_id": seed["user_id"], "items": []})
    assert resp.status_code == 400


def test_list_orders_butuh_user_id(client):
    resp = client.get("/orders")
    assert resp.status_code == 400


def test_list_orders_milik_user(client, seed):
    client.post(
        "/orders",
        json={
            "user_id": seed["user_id"],
            "items": [{"product_id": seed["product_id"], "quantity": 1}],
        },
    )
    resp = client.get(f"/orders?user_id={seed['user_id']}")
    assert resp.status_code == 200
    assert len(resp.get_json()) == 1


def test_get_order_detail(client, seed):
    created = client.post(
        "/orders",
        json={
            "user_id": seed["user_id"],
            "items": [{"product_id": seed["product_id"], "quantity": 1}],
        },
    ).get_json()
    resp = client.get(f"/orders/{created['id']}")
    assert resp.status_code == 200
    assert resp.get_json()["items"][0]["quantity"] == 1


def test_get_order_tidak_ditemukan(client):
    resp = client.get("/orders/999")
    assert resp.status_code == 404


def test_delete_order_berhasil(client, seed):
    created = client.post(
        "/orders",
        json={
            "user_id": seed["user_id"],
            "items": [{"product_id": seed["product_id"], "quantity": 1}],
        },
    ).get_json()
    resp = client.delete(f"/orders/{created['id']}")
    assert resp.status_code == 200


def test_delete_order_tidak_ditemukan(client):
    resp = client.delete("/orders/999")
    assert resp.status_code == 404

def _post_qty_melebihi_stok(client, seed):
    return client.post(
        "/orders",
        json={
            "user_id": seed["user_id"],
            "items": [{"product_id": seed["product_id"], "quantity": 11}],
        },
    )


def test_create_order_qty_melebihi_stok_ditolak(client, seed):
    resp = _post_qty_melebihi_stok(client, seed)
    assert resp.status_code == 422
    error = resp.get_json()["error"]
    assert str(seed["product_id"]) in error
    assert "10" in error
    assert "11" in error


def test_create_order_qty_melebihi_stok_tidak_mengubah_data(app, client, seed):
    resp = _post_qty_melebihi_stok(client, seed)
    assert resp.status_code == 422
    assert _get_stock(app, seed["product_id"]) == 10
    with app.app_context():
        db.session.remove()
        n_orders = db.session.execute(db.select(db.func.count()).select_from(Order)).scalar()
        n_items = db.session.execute(db.select(db.func.count()).select_from(order_items)).scalar()
        db.session.remove()
    assert n_orders == 0
    assert n_items == 0


def _count_orders(app):
    with app.app_context():
        db.session.remove()
        n = db.session.execute(db.select(db.func.count()).select_from(Order)).scalar()
        db.session.remove()
        return n


def test_create_order_item_duplikat_dijumlahkan(app, client, seed):
    resp = client.post(
        "/orders",
        json={
            "user_id": seed["user_id"],
            "items": [
                {"product_id": seed["product_id"], "quantity": 6},
                {"product_id": seed["product_id"], "quantity": 6},
            ],
        },
    )
    assert resp.status_code == 422
    assert _get_stock(app, seed["product_id"]) == 10
    assert _count_orders(app) == 0


def test_create_order_multi_item_gagal_atomik(app, client, seed):
    with app.app_context():
        product2 = Product(
            category_id=seed["category_id"],
            seller_id=seed["user_id"],
            name="Charger",
            price=100000,
            stock=2,
        )
        db.session.add(product2)
        db.session.commit()
        product2_id = product2.id
        db.session.remove()

    resp = client.post(
        "/orders",
        json={
            "user_id": seed["user_id"],
            "items": [
                {"product_id": seed["product_id"], "quantity": 3},
                {"product_id": product2_id, "quantity": 5},
            ],
        },
    )
    assert resp.status_code == 422
    assert _get_stock(app, seed["product_id"]) == 10
    assert _get_stock(app, product2_id) == 2
    assert _count_orders(app) == 0


def test_create_order_commit_gagal_rollback(app, client, seed, monkeypatch):
    from sqlalchemy.exc import IntegrityError

    def boom():
        raise IntegrityError("stmt", {}, Exception("forced"))

    monkeypatch.setattr(db.session, "commit", boom)
    resp = client.post(
        "/orders",
        json={
            "user_id": seed["user_id"],
            "items": [{"product_id": seed["product_id"], "quantity": 3}],
        },
    )
    monkeypatch.undo()
    assert resp.status_code == 422
    assert _get_stock(app, seed["product_id"]) == 10
    assert _count_orders(app) == 0


def test_create_order_update_bersyarat_mencegah_stok_negatif(app, client, seed, monkeypatch):
    """Pemeriksaan awal lolos (stok terbaca 10), tetapi stok di DB sudah turun
    menjadi 3 sebelum UPDATE bersyarat dijalankan, sehingga `stock >= qty` gagal."""
    from app.routes import orders as orders_module

    real_aggregate = orders_module._aggregate_quantities

    def aggregate_lalu_kurangi_stok(items):
        db.session.execute(
            db.update(Product).where(Product.id == seed["product_id"]).values(stock=3)
        )
        return real_aggregate(items)

    monkeypatch.setattr(orders_module, "_aggregate_quantities", aggregate_lalu_kurangi_stok)
    resp = client.post(
        "/orders",
        json={
            "user_id": seed["user_id"],
            "items": [{"product_id": seed["product_id"], "quantity": 5}],
        },
    )
    monkeypatch.undo()
    assert resp.status_code == 422
    assert _get_stock(app, seed["product_id"]) >= 0
    assert _count_orders(app) == 0
