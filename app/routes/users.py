import re

from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError
from werkzeug.security import generate_password_hash

from ..extensions import db
from ..models import User

users_bp = Blueprint("users", __name__)

EMAIL_RE = re.compile(
    r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9\-]+(\.[A-Za-z0-9\-]+)*\.[A-Za-z]{2,}$"
)
MAX_USERNAME_LENGTH = 80
MAX_EMAIL_LENGTH = 150
MIN_PASSWORD_LENGTH = 8
MAX_PASSWORD_LENGTH = 128


@users_bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}
    username = data.get("username")
    email = data.get("email")
    password = data.get("password")

    # Ketiga field wajib ada dan berupa teks
    if not all(isinstance(v, str) for v in (username, email, password)):
        return jsonify(error="username, email, dan password wajib diisi (berupa teks)"), 400

    username = username.strip()
    email = email.strip().lower()

    if not username or not email or not password:
        return jsonify(error="username, email, dan password wajib diisi"), 400
    if len(username) > MAX_USERNAME_LENGTH:
        return jsonify(error=f"username maksimal {MAX_USERNAME_LENGTH} karakter"), 400
    if len(email) > MAX_EMAIL_LENGTH or not EMAIL_RE.match(email):
        return jsonify(error="format email tidak valid"), 400
    if len(password) < MIN_PASSWORD_LENGTH:
        return jsonify(error=f"password minimal {MIN_PASSWORD_LENGTH} karakter"), 400
    if len(password) > MAX_PASSWORD_LENGTH:
        return jsonify(error=f"password maksimal {MAX_PASSWORD_LENGTH} karakter"), 400

    existing = db.session.execute(
        db.select(User).where((User.username == username) | (User.email == email))
    ).first()
    if existing:
        return jsonify(error="username atau email sudah terdaftar"), 409

    user = User(
        username=username,
        email=email,
        password_hash=generate_password_hash(password),
    )
    db.session.add(user)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(error="username atau email sudah terdaftar"), 409

    return jsonify(user.to_dict()), 201


@users_bp.get("/users/<int:user_id>")
def get_user(user_id):
    user = db.session.get(User, user_id)
    if user is None:
        return jsonify(error="User tidak ditemukan"), 404
    return jsonify(user.to_dict())