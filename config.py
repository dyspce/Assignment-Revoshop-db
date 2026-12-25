import os

from dotenv import load_dotenv

load_dotenv()


def _parse_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


class Config:
    SQLALCHEMY_DATABASE_URI = os.getenv("SQLALCHEMY_DATABASE_URI")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = os.getenv("SECRET_KEY")
    DEBUG = _parse_bool(os.getenv("FLASK_DEBUG"), default=False)

    if not SQLALCHEMY_DATABASE_URI:
        raise RuntimeError(
            "SQLALCHEMY_DATABASE_URI belum diset. Salin .env.example menjadi .env "
            "lalu isi password PostgreSQL."
        )

    if not SECRET_KEY:
        raise RuntimeError(
            "SECRET_KEY belum diset. Tambahkan SECRET_KEY di file .env."
        )


class TestConfig:
    """Dipakai pytest (tests/conftest.py): database TERPISAH dari revoshop_db,
    supaya data seed/tugas tidak ikut terhapus saat tes berjalan."""

    SQLALCHEMY_DATABASE_URI = os.getenv("TEST_DATABASE_URI")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = os.getenv("SECRET_KEY", "test-secret-key")
    DEBUG = False
    TESTING = True

    if not SQLALCHEMY_DATABASE_URI:
        raise RuntimeError(
            "TEST_DATABASE_URI belum diset. Tambahkan baris TEST_DATABASE_URI "
            "di file .env, menunjuk ke database KOSONG khusus tes "
            "(misalnya revoshop_test_db), bukan revoshop_db."
        )