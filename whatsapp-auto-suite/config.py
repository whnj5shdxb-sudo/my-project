import os
from dotenv import load_dotenv
import secrets

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ENV_PATH = os.path.join(BASE_DIR, ".env")
if os.path.exists(ENV_PATH):
    load_dotenv(ENV_PATH)

DATA_DIR = os.getenv("CM_DATA_DIR")
if DATA_DIR:
    os.makedirs(DATA_DIR, exist_ok=True)

PUBLIC_DOMAIN = os.getenv("PUBLIC_DOMAIN", "hkd.llc").strip()


def _get_or_create_secret_key():
    # Persist SECRET_KEY for desktop usage so JWT stays valid across restarts.
    explicit = os.getenv("SECRET_KEY")
    if explicit:
        return explicit
    if not DATA_DIR:
        return "dev"
    secret_path = os.path.join(DATA_DIR, "secret_key.txt")
    try:
        if os.path.exists(secret_path):
            with open(secret_path, "r", encoding="utf-8") as f:
                v = f.read().strip()
                if v:
                    return v
    except Exception:
        pass
    v = secrets.token_hex(32)
    try:
        with open(secret_path, "w", encoding="utf-8") as f:
            f.write(v)
    except Exception:
        pass
    return v


def _build_csp():
    # Keep localhost for desktop runtime and allow production web domain.
    default_connect = [
        "'self'",
        "http://127.0.0.1:5001",
        "http://localhost:5001",
        f"https://{PUBLIC_DOMAIN}",
        f"https://www.{PUBLIC_DOMAIN}",
        f"http://{PUBLIC_DOMAIN}",
        f"http://www.{PUBLIC_DOMAIN}",
    ]
    connect_src = os.getenv("CSP_CONNECT_SRC", " ".join(default_connect)).strip()
    return (
        "default-src 'self' 'unsafe-inline' data: blob:; "
        f"connect-src {connect_src}; "
        "img-src 'self' data: blob: https:;"
    )


class Config:
    SECRET_KEY = _get_or_create_secret_key()
    ENV = os.getenv("APP_ENV", "development").lower()
    DEBUG = ENV != "production"
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        "sqlite:///"
        + (
            os.path.join(DATA_DIR, "data.db")
            if DATA_DIR
            else os.path.join(BASE_DIR, "data.db")
        ),
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    CORS_ORIGINS = os.getenv(
        "CORS_ORIGINS",
        ",".join(
            [
                f"https://{PUBLIC_DOMAIN}",
                f"https://www.{PUBLIC_DOMAIN}",
                f"http://{PUBLIC_DOMAIN}",
                f"http://www.{PUBLIC_DOMAIN}",
                "http://127.0.0.1:5001",
                "http://localhost:5001",
            ]
        ),
    )
    AUTH_EXEMPT_PATHS = {
        "/api/auth/login",
        "/api/auth/setup",
        "/api/auth/status",
        "/api/auth/license/status",
        "/api/auth/license/activate",
        "/api/auth/request-email-code",
        "/api/auth/email-login",
        "/api/auth/request-password-reset",
        "/api/auth/reset-password",
        "/api/health",
        "/api/health/system",
        "/metrics",
    }
    SECURITY_HEADERS = {
        "X-Content-Type-Options": "nosniff",
        "X-Frame-Options": "DENY",
        "Referrer-Policy": "no-referrer",
        "Content-Security-Policy": _build_csp(),
    }
    UPLOAD_FOLDER = os.getenv(
        "UPLOAD_FOLDER",
        os.path.join(DATA_DIR, "uploads") if DATA_DIR else os.path.join(BASE_DIR, "uploads"),
    )
    CELERY_BROKER_URL = os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/0")
    CELERY_RESULT_BACKEND = os.getenv("CELERY_RESULT_BACKEND", CELERY_BROKER_URL)
