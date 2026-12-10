from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError
from werkzeug.security import generate_password_hash

from ..extensions import db
from ..models import User

users_bp = Blueprint("users", __name__)


@users_bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not username or not email or not password:
        return jsonify(error="username, email, dan password wajib diisi"), 400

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
