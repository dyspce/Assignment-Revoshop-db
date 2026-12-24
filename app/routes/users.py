from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError
from werkzeug.security import generate_password_hash

from ..extensions import db
from ..models import User
from ..validation import validate_registration

users_bp = Blueprint("users", __name__)


@users_bp.post("/users")
def register():
    data, error = validate_registration(request.get_json(silent=True))
    if error:
        return jsonify(error=error), 400

    existing = db.session.execute(
        db.select(User).where(
            (User.username == data["username"]) | (User.email == data["email"])
        )
    ).first()
    if existing:
        return jsonify(error="username atau email sudah terdaftar"), 409

    user = User(
        username=data["username"],
        email=data["email"],
        password_hash=generate_password_hash(data["password"]),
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