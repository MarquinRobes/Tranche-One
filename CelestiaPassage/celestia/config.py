"""Application configuration. Everything sensitive comes from environment variables."""
import os
import secrets
from datetime import timedelta
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
INSTANCE_DIR = BASE_DIR / "instance"


def load_secret_key():
    """Use SECRET_KEY from the environment, or create a private one on first run."""
    env_key = os.environ.get("SECRET_KEY")
    if env_key:
        return env_key
    INSTANCE_DIR.mkdir(exist_ok=True)
    key_file = INSTANCE_DIR / "secret_key"
    if not key_file.exists():
        key_file.write_text(secrets.token_hex(32))
        try:
            os.chmod(key_file, 0o600)
        except OSError:
            pass
    return key_file.read_text().strip()


def default_config():
    return {
        "SECRET_KEY": None,  # filled in by create_app() unless a test overrides it
        "DATABASE": os.environ.get("DATABASE_PATH", str(INSTANCE_DIR / "celestia.db")),
        "SESSION_COOKIE_NAME": "cp_session",
        "SESSION_COOKIE_HTTPONLY": True,
        "SESSION_COOKIE_SAMESITE": "Lax",
        "SESSION_COOKIE_SECURE": os.environ.get("COOKIE_SECURE", "0") == "1",
        "PERMANENT_SESSION_LIFETIME": timedelta(hours=8),
        "MAX_CONTENT_LENGTH": 64 * 1024,
        "SEED_DEMO_DATA": os.environ.get("SEED_DEMO_DATA", "1") == "1",
        "DIRECTOR_EMAIL": os.environ.get("DIRECTOR_EMAIL", "director@celestiapassage.com"),
        "DIRECTOR_PASSWORD": os.environ.get("DIRECTOR_PASSWORD", "director123"),
        "PASSWORD_HASH_METHOD": "scrypt",
        "LOGIN_MAX_FAILURES": 5,
        "LOGIN_WINDOW_SECONDS": 15 * 60,
    }
