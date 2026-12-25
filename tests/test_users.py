def test_register_berhasil(client):
    resp = client.post(
        "/users",
        json={"username": "dina", "email": "dina@revoshop.test", "password": "rahasia123"},
    )
    assert resp.status_code == 201
    data = resp.get_json()
    assert data["username"] == "dina"
    assert "password" not in data
    assert "password_hash" not in data


def test_register_duplikat_ditolak(client):
    body = {"username": "dina", "email": "dina@revoshop.test", "password": "rahasia123"}
    client.post("/users", json=body)
    resp = client.post("/users", json=body)
    assert resp.status_code == 409


def test_register_email_tidak_valid(client):
    resp = client.post(
        "/users",
        json={"username": "dina", "email": "bukan-email", "password": "rahasia123"},
    )
    assert resp.status_code == 400


def test_register_password_terlalu_pendek(client):
    resp = client.post(
        "/users",
        json={"username": "dina", "email": "dina@revoshop.test", "password": "123"},
    )
    assert resp.status_code == 400


def test_get_user_ditemukan(client, seed):
    resp = client.get(f"/users/{seed['user_id']}")
    assert resp.status_code == 200
    assert resp.get_json()["username"] == seed["username"]


def test_get_user_tidak_ditemukan(client):
    resp = client.get("/users/999")
    assert resp.status_code == 404