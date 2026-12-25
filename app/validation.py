import re

EMAIL_RE = re.compile(
    r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9\-]+(\.[A-Za-z0-9\-]+)*\.[A-Za-z]{2,}$"
)
MAX_USERNAME_LENGTH = 80
MAX_EMAIL_LENGTH = 150
MIN_PASSWORD_LENGTH = 8
MAX_PASSWORD_LENGTH = 128


def validate_username(username):
    """Kembalikan pesan error (str), atau None kalau username valid."""
    if not username:
        return "username wajib diisi"
    if len(username) > MAX_USERNAME_LENGTH:
        return f"username maksimal {MAX_USERNAME_LENGTH} karakter"
    return None


def validate_email(email):
    """Kembalikan pesan error (str), atau None kalau email valid."""
    if not email:
        return "email wajib diisi"
    if len(email) > MAX_EMAIL_LENGTH or not EMAIL_RE.match(email):
        return "format email tidak valid"
    return None


def validate_password(password):
    """Kembalikan pesan error (str), atau None kalau password valid."""
    if not password:
        return "password wajib diisi"
    if len(password) < MIN_PASSWORD_LENGTH:
        return f"password minimal {MIN_PASSWORD_LENGTH} karakter"
    if len(password) > MAX_PASSWORD_LENGTH:
        return f"password maksimal {MAX_PASSWORD_LENGTH} karakter"
    return None


def validate_registration(data):
    """Validasi body JSON untuk register.

    Mengembalikan (data_bersih, None) kalau valid,
    atau (None, pesan_error) kalau tidak valid.
    """
    if not isinstance(data, dict):
        return None, "body harus berupa objek JSON"

    username = data.get("username")
    email = data.get("email")
    password = data.get("password")

    if not all(isinstance(v, str) for v in (username, email, password)):
        return None, "username, email, dan password wajib diisi (berupa teks)"

    username = username.strip()
    email = email.strip().lower()

    error = (
        validate_username(username)
        or validate_email(email)
        or validate_password(password)
    )
    if error:
        return None, error

    return {"username": username, "email": email, "password": password}, None

# ---------------------------------------------------------------------------
# Validasi untuk Product Module (Checkpoint 3)
# ---------------------------------------------------------------------------
import math

MAX_PRODUCT_NAME_LENGTH = 150
MAX_PRICE = 99999999.99  # batas kolom NUMERIC(10,2)


def _is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _is_positive_int(value):
    return isinstance(value, int) and not isinstance(value, bool) and value >= 1


def validate_product(data, partial=False):
    """Validasi body JSON untuk POST /products (partial=False)
    dan PUT /products/<id> (partial=True).

    Mengembalikan (data_bersih, None, None) kalau valid,
    atau (None, pesan_error, status_code) kalau tidak valid.
    """
    if not isinstance(data, dict):
        return None, "Request body must be a JSON object", 400
    if not data:
        if partial:
            return None, "No fields provided to update", 400
        return None, "Request body must be a JSON object", 400

    if not partial:
        for field in ("name", "price", "category_id", "seller_id"):
            if data.get(field) is None:
                return None, f"{field} is required", 400

    cleaned = {}

    if "name" in data:
        name = data["name"]
        if not isinstance(name, str) or not name.strip():
            return None, "name must be a non-empty string", 422
        if len(name.strip()) > MAX_PRODUCT_NAME_LENGTH:
            return None, f"name must be at most {MAX_PRODUCT_NAME_LENGTH} characters", 422
        cleaned["name"] = name.strip()

    if "price" in data:
        price = data["price"]
        if (
            not _is_number(price)
            or not math.isfinite(price)
            or price < 0
            or price > MAX_PRICE
        ):
            return None, "price must be a non-negative number", 422
        cleaned["price"] = price

    if "stock" in data:
        stock = data["stock"]
        if not isinstance(stock, int) or isinstance(stock, bool) or stock < 0:
            return None, "stock must be a non-negative integer", 422
        cleaned["stock"] = stock

    for field in ("category_id", "seller_id"):
        if field in data:
            value = data[field]
            if not _is_positive_int(value):
                return None, f"{field} must be a positive integer", 422
            cleaned[field] = value

    if "description" in data:
        description = data["description"]
        if description is not None and not isinstance(description, str):
            return None, "description must be a string or null", 422
        cleaned["description"] = description

    return cleaned, None, None


# ---------------------------------------------------------------------------
# Validasi untuk Category Module (Checkpoint 3)
# ---------------------------------------------------------------------------
MAX_CATEGORY_NAME_LENGTH = 100


def validate_category(data, partial=False):
    """Validasi body JSON untuk POST /categories (partial=False)
    dan PUT /categories/<id> (partial=True).

    Mengembalikan (data_bersih, None, None) kalau valid,
    atau (None, pesan_error, status_code) kalau tidak valid.
    """
    if not isinstance(data, dict):
        return None, "Request body must be a JSON object", 400
    if not data:
        if partial:
            return None, "No fields provided to update", 400
        return None, "Request body must be a JSON object", 400

    if not partial and data.get("name") is None:
        return None, "name is required", 400

    cleaned = {}
    if "name" in data:
        name = data["name"]
        if not isinstance(name, str) or not name.strip():
            return None, "name must be a non-empty string", 422
        if len(name.strip()) > MAX_CATEGORY_NAME_LENGTH:
            return None, f"name must be at most {MAX_CATEGORY_NAME_LENGTH} characters", 422
        cleaned["name"] = name.strip()

    return cleaned, None, None


# ---------------------------------------------------------------------------
# Validasi untuk Order Module (Checkpoint 3)
# ---------------------------------------------------------------------------

# Status yang dianggap "aktif" (dipakai products.py untuk guard delete produk)
ACTIVE_ORDER_STATUSES = ("pending", "paid", "shipped")
VALID_ORDER_STATUSES = ("pending", "paid", "shipped", "completed", "cancelled")


def validate_order_create(data):
    """Validasi body JSON untuk POST /orders.

    Bentuk yang diharapkan:
    {"user_id": 1, "items": [{"product_id": 1, "quantity": 2}, ...]}

    Mengembalikan (data_bersih, None, None) kalau valid,
    atau (None, pesan_error, status_code) kalau tidak valid.
    """
    if not isinstance(data, dict) or not data:
        return None, "Request body must be a JSON object", 400

    user_id = data.get("user_id")
    if not _is_positive_int(user_id):
        return None, "user_id must be a positive integer", 400

    items = data.get("items")
    if not isinstance(items, list) or not items:
        return None, "items must be a non-empty list", 400

    cleaned_items = []
    for index, item in enumerate(items):
        if not isinstance(item, dict):
            return None, f"items[{index}] must be an object", 400
        product_id = item.get("product_id")
        quantity = item.get("quantity")
        if not _is_positive_int(product_id):
            return None, f"items[{index}].product_id must be a positive integer", 400
        if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity < 1:
            return None, f"items[{index}].quantity must be a positive integer", 400
        cleaned_items.append({"product_id": product_id, "quantity": quantity})

    return {"user_id": user_id, "items": cleaned_items}, None, None

def validate_order_update(data):
    """Validasi body JSON untuk PUT /orders/<id>.

    Saat ini mendukung pembaruan status sesuai ck_orders_status_valid.
    Mengembalikan (data_bersih, None, None) kalau valid,
    atau (None, pesan_error, status_code) kalau tidak valid.
    """
    if not isinstance(data, dict) or not data:
        return None, "No fields provided to update", 400

    status_val = data.get("status")
    if not isinstance(status_val, str) or status_val not in VALID_ORDER_STATUSES:
        return (
            None,
            f"status must be one of: {', '.join(VALID_ORDER_STATUSES)}",
            422,
        )

    return {"status": status_val}, None, None