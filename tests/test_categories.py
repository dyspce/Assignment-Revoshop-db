
# tests/test_categories.py

# ============================================================
# GET /categories
# ============================================================

def test_list_categories(client, seed):
    resp = client.get("/categories")

    assert resp.status_code == 200
    data = resp.get_json()

    assert isinstance(data, list)
    assert len(data) == 1
    assert data[0]["name"] == "Elektronik"


def test_list_categories_kosong(client):
    resp = client.get("/categories")

    assert resp.status_code == 200
    assert resp.get_json() == []


# ============================================================
# GET /categories/<id>
# ============================================================

def test_get_category_berhasil(client, seed):
    resp = client.get(f"/categories/{seed['category_id']}")

    assert resp.status_code == 200
    data = resp.get_json()

    assert data["id"] == seed["category_id"]
    assert data["name"] == "Elektronik"
    assert isinstance(data["products"], list)
    assert len(data["products"]) == 1


def test_get_category_tidak_ditemukan(client):
    resp = client.get("/categories/999")

    assert resp.status_code == 404
    assert resp.get_json()["error"] == "Kategori tidak ditemukan"


# ============================================================
# POST /categories
# ============================================================

def test_create_category_berhasil(client):
    resp = client.post(
        "/categories",
        json={"name": "Fashion"}
    )

    assert resp.status_code == 201
    data = resp.get_json()

    assert data["name"] == "Fashion"
    assert "id" in data


def test_create_category_body_kosong(client):
    resp = client.post("/categories", json={})

    assert resp.status_code == 400
    assert "error" in resp.get_json()


def test_create_category_name_kosong(client):
    resp = client.post(
        "/categories",
        json={"name": ""}
    )

    assert resp.status_code == 422
    assert "error" in resp.get_json()


def test_create_category_name_bukan_string(client):
    resp = client.post(
        "/categories",
        json={"name": 123}
    )

    assert resp.status_code == 422
    assert "error" in resp.get_json()


def test_create_category_duplikat(client):
    client.post("/categories", json={"name": "Fashion"})

    resp = client.post(
        "/categories",
        json={"name": "Fashion"}
    )

    assert resp.status_code == 409
    assert resp.get_json()["error"] == "Nama kategori sudah terdaftar"


# ============================================================
# PUT /categories/<id>
# ============================================================

def test_update_category_berhasil(client):
    created = client.post(
        "/categories",
        json={"name": "Fashion"}
    ).get_json()

    resp = client.put(
        f"/categories/{created['id']}",
        json={"name": "Fashion Pria"}
    )

    assert resp.status_code == 200
    assert resp.get_json()["name"] == "Fashion Pria"


def test_update_category_tidak_ditemukan(client):
    resp = client.put(
        "/categories/999",
        json={"name": "Fashion"}
    )

    assert resp.status_code == 404
    assert resp.get_json()["error"] == "Kategori tidak ditemukan"


def test_update_category_body_kosong(client):
    created = client.post(
        "/categories",
        json={"name": "Fashion"}
    ).get_json()

    resp = client.put(
        f"/categories/{created['id']}",
        json={}
    )

    assert resp.status_code == 400
    assert "error" in resp.get_json()


def test_update_category_name_tidak_valid(client):
    created = client.post(
        "/categories",
        json={"name": "Fashion"}
    ).get_json()

    resp = client.put(
        f"/categories/{created['id']}",
        json={"name": ""}
    )

    assert resp.status_code == 422
    assert "error" in resp.get_json()


def test_update_category_duplikat(client):
    first = client.post(
        "/categories",
        json={"name": "Fashion"}
    ).get_json()

    second = client.post(
        "/categories",
        json={"name": "Elektronik"}
    ).get_json()

    resp = client.put(
        f"/categories/{second['id']}",
        json={"name": "Fashion"}
    )

    assert resp.status_code == 409
    assert resp.get_json()["error"] == "Nama kategori sudah terdaftar"


# ============================================================
# DELETE /categories/<id>
# ============================================================

def test_delete_category_berhasil(client):
    created = client.post(
        "/categories",
        json={"name": "Fashion"}
    ).get_json()

    resp = client.delete(
        f"/categories/{created['id']}"
    )

    assert resp.status_code == 200
    assert resp.get_json()["message"] == "Kategori dihapus"

    # Memastikan kategori benar-benar sudah terhapus
    check = client.get(f"/categories/{created['id']}")
    assert check.status_code == 404


def test_delete_category_tidak_ditemukan(client):
    resp = client.delete("/categories/999")

    assert resp.status_code == 404
    assert resp.get_json()["error"] == "Kategori tidak ditemukan"


def test_delete_category_masih_memiliki_produk(client, seed):
    resp = client.delete(
        f"/categories/{seed['category_id']}"
    )

    assert resp.status_code == 409
    assert "error" in resp.get_json()
