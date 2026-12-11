"""Configuration. Everything sensitive comes from environment variables."""
import os
import secrets
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def _secret_key():
    key = os.environ.get("CP_SECRET_KEY")
    if key:
        return key
    # Dev fallback: generate once and keep in instance/ (never committed, 0600).
    inst = BASE_DIR / "instance"
    inst.mkdir(exist_ok=True)
    f = inst / "secret.key"
    if not f.exists():
        f.write_text(secrets.token_hex(32))
        try:
            f.chmod(0o600)
        except OSError:
            pass
    return f.read_text().strip()


class Config:
    SECRET_KEY = _secret_key()
    DB_HOST = os.environ.get("CP_DB_HOST", "localhost")
    DB_PORT = int(os.environ.get("CP_DB_PORT", "3306"))
    DB_USER = os.environ.get("CP_DB_USER", "root")
    DB_PASSWORD = os.environ.get("CP_DB_PASSWORD", "root")
    DB_NAME = os.environ.get("CP_DB_NAME", "celestia_passage")

    TIMEZONE = os.environ.get("CP_TIMEZONE", "Asia/Manila")
    PAYMENT_WINDOW_HOURS = int(os.environ.get("CP_PAYMENT_HOURS", "48"))
    MAX_FAILED_LOGINS = 5
    LOCK_MINUTES = 10
    PAGE_SIZE = 10

    # Session / cookie hardening
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.environ.get("CP_COOKIE_SECURE", "0") == "1"  # set 1 behind HTTPS
    SESSION_COOKIE_NAME = "cp_session"
    PERMANENT_SESSION_LIFETIME = 30 * 60  # 30 minutes idle timeout (refreshed each request)
    MAX_CONTENT_LENGTH = 64 * 1024  # forms only
    JSON_SORT_KEYS = False
