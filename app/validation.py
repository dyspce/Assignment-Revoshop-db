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