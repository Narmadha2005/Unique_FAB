"""Application configuration for the Unique Fabricators Smart Company Portal."""

from datetime import timedelta
import os
from pathlib import Path
import secrets

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


def _load_or_create_secret_key() -> str:
    """Return SECRET_KEY from environment, or persist a generated key for local dev."""
    env_key = os.environ.get("SECRET_KEY")
    if env_key:
        return env_key

    instance_dir = BASE_DIR / "instance"
    key_file = instance_dir / ".secret_key"
    try:
        if key_file.exists():
            stored_key = key_file.read_text(encoding="utf-8").strip()
            if len(stored_key) >= 32:
                return stored_key
        instance_dir.mkdir(parents=True, exist_ok=True)
        generated = secrets.token_hex(32)
        key_file.write_text(generated, encoding="utf-8")
        return generated
    except OSError:
        return secrets.token_hex(32)


class Config:
    """Base configuration loaded by Flask."""

    SECRET_KEY = _load_or_create_secret_key()
    DATABASE_PATH = Path(
        os.environ.get("DATABASE_PATH", str(BASE_DIR / "uniquefabricators.db"))
    )

    # Session & cookie security
    SESSION_COOKIE_NAME = "uf_portal_session"
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = (
        os.environ.get("SESSION_COOKIE_SECURE", "false").lower() == "true"
    )
    PERMANENT_SESSION_LIFETIME = timedelta(
        days=int(os.environ.get("SESSION_LIFETIME_DAYS", "7"))
    )

    # CSRF protection
    WTF_CSRF_ENABLED = True
    WTF_CSRF_TIME_LIMIT = 3600

    # App metadata
    COMPANY_NAME = "Unique Fabricators"
    COMPANY_WEBSITE = "https://uniquefabricators.in/"
    COMPANY_EMAIL = "admin@uniquefabricators.in"
    COMPANY_ALT_EMAIL = "uniquepeb.cbe@gmail.com"
    COMPANY_PHONE = "+91-9842228382"
    COMPANY_ADDRESS = (
        "10/3, Athipalayam Road, Chinnavedampatti, Coimbatore, Tamil Nadu - 641006, India"
    )
    COMPANY_TAGLINE = (
        "We believe in QUALITY AND REPUTATION with a strong focus on "
        "SERVICE TO OUR CUSTOMERS."
    )
    COMPANY_SHORT_TAGLINE = (
        "Quality and Reputation with a strong focus on Service to Our Customers."
    )
    COMPANY_DESCRIPTION = (
        "Unique Fabricators specializes in structural fabrication works for different "
        "construction patterns. The company provides solutions for complex structural "
        "designs with a focus on quality, engineering expertise and customer satisfaction."
    )
