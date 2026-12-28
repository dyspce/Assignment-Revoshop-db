import os
import random

from locust import HttpUser, task, between

# user_id yang dipakai untuk membuat order; dapat diubah lewat environment
USER_ID = int(os.getenv("LOCUST_USER_ID", "1"))


def _json_or_fail(resp):
    """Urai body JSON dari resp (catch_response). Jika tidak valid,
    tandai resp gagal dan kembalikan None."""
    try:
        return resp.json()
    except ValueError:
        resp.failure("Respons bukan JSON valid")
        return None


class RevoShopUser(HttpUser):
    # Jeda antar-request setiap user: 1 sampai 3 detik
    wait_time = between(1, 3)

    @task(3)
    def shop_flow(self):
        # Langkah 1: daftar produk
        with self.client.get(
            "/products", name="GET /products", catch_response=True
        ) as resp:
            if resp.status_code != 200:
                resp.failure(f"Status {resp.status_code}, diharapkan 200")
                return
            products = _json_or_fail(resp)
            if products is None:
                return
            if not isinstance(products, list):
                resp.failure("Respons bukan list")
                return
            in_stock = [
                p for p in products
                if isinstance(p, dict)
                and "id" in p
                and isinstance(p.get("stock"), int)
                and p["stock"] > 0
            ]
            if not in_stock:
                # Tidak ada produk berstok: bukan kegagalan
                resp.success()
                return
            product_id = random.choice(in_stock)["id"]
            resp.success()

        # Langkah 2: detail produk
        with self.client.get(
            f"/products/{product_id}",
            name="GET /products/[id]",
            catch_response=True,
        ) as resp:
            if resp.status_code != 200:
                resp.failure(f"Status {resp.status_code}, diharapkan 200")
                return
            resp.success()

        # Langkah 3: buat order
        payload = {
            "user_id": USER_ID,
            "items": [{"product_id": product_id, "quantity": 1}],
        }
        with self.client.post(
            "/orders", json=payload, name="POST /orders", catch_response=True
        ) as resp:
            if resp.status_code == 422:
                body = _json_or_fail(resp)
                if body is None:
                    return
                if not isinstance(body, dict):
                    resp.failure("Respons 422 bukan objek JSON")
                    return
                if "Stok" in str(body.get("error", "")):
                    # Stok habis: perilaku benar, hentikan alur
                    resp.success()
                    return
                resp.failure(f"422: {body.get('error')}")
                return
            if resp.status_code != 201:
                resp.failure(f"Status {resp.status_code}, diharapkan 201")
                return
            body = _json_or_fail(resp)
            if body is None:
                return
            order_id = body.get("id") if isinstance(body, dict) else None
            if order_id is None:
                resp.failure("Respons tidak memuat id order")
                return
            resp.success()

        # Langkah 4: detail order
        with self.client.get(
            f"/orders/{order_id}",
            name="GET /orders/[id]",
            catch_response=True,
        ) as resp:
            if resp.status_code != 200:
                resp.failure(f"Status {resp.status_code}, diharapkan 200")
                return
            resp.success()

    @task(2)
    def get_categories(self):
        self.client.get(
            "/categories",
            name="GET /categories"
        )

    @task(1)
    def check_database(self):
        self.client.get(
            "/health/db",
            name="GET /health/db"
        )
