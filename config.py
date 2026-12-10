import os

from dotenv import load_dotenv

load_dotenv()


class Config:
    SQLALCHEMY_DATABASE_URI = os.getenv("SQLALCHEMY_DATABASE_URI")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    if not SQLALCHEMY_DATABASE_URI:
        raise RuntimeError(
            "SQLALCHEMY_DATABASE_URI belum diset. Salin .env.example menjadi .env "
            "lalu isi password PostgreSQL."
        )
