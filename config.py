"""Configuration loaded from environment variables (see .env.example)."""
import os


def bool_env(name: str, default: str = "0") -> bool:
    return os.environ.get(name, default).lower() in ("1", "true", "yes", "on")


class Config:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    DATA_DIR = os.environ.get("DATA_DIR", BASE_DIR)
    SECRET_KEY = os.environ.get("SECRET_KEY", "change-me-in-production")
    DATABASE_URL = os.environ.get(
        "DATABASE_URL", "sqlite:///" + os.path.join(DATA_DIR, "openticket.db")
    )
    SQLALCHEMY_DATABASE_URI = DATABASE_URL.replace("postgres://", "postgresql://")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    UPLOAD_DIR = os.environ.get("UPLOAD_DIR", os.path.join(DATA_DIR, "uploads"))
    MAX_CONTENT_LENGTH = int(os.environ.get("MAX_ATTACHMENT_MB", "10")) * 1024 * 1024

    BASE_URL = os.environ.get("BASE_URL", "http://localhost:5000")
    DEFAULT_LANG = os.environ.get("DEFAULT_LANG", "fi")

    ADMIN_EMAILS = [e.strip().lower() for e in os.environ.get("ADMIN_EMAILS", "").split(",") if e.strip()]

    MAIL_ENABLED = bool_env("MAIL_ENABLED")
    MAIL_HOST = os.environ.get("MAIL_HOST", "")
    MAIL_PORT = int(os.environ.get("MAIL_PORT", "587"))
    MAIL_USER = os.environ.get("MAIL_USER", "")
    MAIL_PASSWORD = os.environ.get("MAIL_PASSWORD", "")
    MAIL_USE_TLS = bool_env("MAIL_USE_TLS", "1")
    MAIL_FROM = os.environ.get("MAIL_FROM", "")
