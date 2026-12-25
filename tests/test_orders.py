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