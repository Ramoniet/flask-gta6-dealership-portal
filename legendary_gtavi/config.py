import os


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY")
    ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "vicecity2026")
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        "sqlite:////tmp/concesionario.sqlite3" if os.getenv("VERCEL") else "sqlite:///concesionario.sqlite3",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = "/tmp/subidas" if os.getenv("VERCEL") else None
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024
    PROPAGATE_EXCEPTIONS = False
    SESSION_COOKIE_SAMESITE = "Lax"
    SALDO_INICIAL = 5_000_000