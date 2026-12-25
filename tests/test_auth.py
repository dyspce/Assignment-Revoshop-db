def test_login_berhasil_dengan_username(client, seed):
    resp = client.post(
        "/auth/login", json={"username": seed["username"], "password": "rahasia123"}
    )
    assert resp.status_code == 200
    assert resp.get_json()["id"] == seed["user_id"]


def test_login_password_salah(client, seed):
    resp = client.post(
        "/auth/login", json={"username": seed["username"], "password": "salah"}
    )
    assert resp.status_code == 401


def test_login_user_tidak_ada(client):
    resp = client.post("/auth/login", json={"username": "ghaib", "password": "apapun"})
    assert resp.status_code == 401


def test_login_tanpa_password(client, seed):
    resp = client.post("/auth/login", json={"username": seed["username"]})
    assert resp.status_code == 400