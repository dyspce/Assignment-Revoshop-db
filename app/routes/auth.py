from flask import Blueprint, jsonify, request
from werkzeug.security import check_password_hash

from ..extensions import db
from ..models import User

auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/auth/login")
def login():
    """Login sederhana (Checkpoint 3): tanpa session/token.
    Client mengirim username ATAU email, plus password.
    Berhasil -> 200 dengan data user. Tidak perlu header Authorization
    untuk endpoint lain; cukup kirim user_id di body/params seperti
    pola POST/PUT yang lain (lihat catatan "logged-in user" di soal)."""
    data = request.get_json(silent=True) or {}
    identifier = data.get("username") or data.get("email")
    password = data.get("password")

    if (
        not isinstance(identifier, str)
        or not identifier.strip()
        or not isinstance(password, str)
        or not password
    ):
        return jsonify(error="username/email dan password wajib diisi"), 400

    identifier = identifier.strip()
    if "@" in identifier:
        user = db.session.execute(
            db.select(User).where(User.email == identifier.lower())
        ).scalar_one_or_none()
    else:
        user = db.session.execute(
            db.select(User).where(User.username == identifier)
        ).scalar_one_or_none()

    if user is None or not check_password_hash(user.password_hash, password):
        return jsonify(error="username/email atau password salah"), 401

    return jsonify(user.to_dict()), 200