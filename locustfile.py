
from locust import HttpUser, task, between


class RevoShopUser(HttpUser):
    # Jeda antar-request setiap user: 1 sampai 3 detik
    wait_time = between(1, 3)

    @task(3)
    def get_products(self):
        self.client.get(
            "/products",
            name="GET /products"
        )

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
