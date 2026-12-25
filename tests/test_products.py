def test_list_products(client, seed):
    resp = client.get("/products")
    assert resp.status_code == 200
    data = resp.get_json()
    assert len(data) == 1
    assert data[0]["name"] == "Earphone Bluetooth"


def test_get_product_ditemukan(client, seed):
    resp = client.get(f"/products/{seed['product_id']}")
    assert resp.status_code == 200
    assert resp.get_json()["name"] == "Earphone Bluetooth"


def test_get_product_tidak_ditemukan(client):
    resp = client.get("/products/999")
    assert resp.status_code == 404


def test_create_product_berhasil(client, seed):
    resp = client.post(
        "/products",
        json={
            "name": "Headset Gaming",
            "price": 350000,
            "stock": 5,
            "category_id": seed["category_id"],
            "seller_id": seed["user_id"],
        },
    )
    assert resp.status_code == 201
    assert resp.get_json()["price"] == 350000.0


def test_create_product_harga_negatif(client, seed):
    resp = client.post(
        "/products",
        json={
            "name": "Rusak",
            "price": -5,
            "category_id": seed["category_id"],
            "seller_id": seed["user_id"],
        },
    )
    assert resp.status_code == 422


def test_create_product_category_tidak_ada(client, seed):
    resp = client.post(
        "/products",
        json={
            "name": "Rusak",
            "price": 1000,
            "category_id": 999,
            "seller_id": seed["user_id"],
        },
    )
    assert resp.status_code == 422


def test_update_product_sebagian(client, seed):
    resp = client.put(f"/products/{seed['product_id']}", json={"price": 300000})
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["price"] == 300000.0
    assert data["name"] == "Earphone Bluetooth"  # field lain tidak berubah


def test_delete_product_tanpa_order_berhasil(client, seed):
    resp = client.delete(f"/products/{seed['product_id']}")
    assert resp.status_code == 200


def test_delete_product_diblokir_jika_order_aktif(client, seed):
    client.post(
        "/orders",
        json={
            "user_id": seed["user_id"],
            "items": [{"product_id": seed["product_id"], "quantity": 1}],
        },
    )
    resp = client.delete(f"/products/{seed['product_id']}")
    assert resp.status_code == 409