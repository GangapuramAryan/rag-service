"""Security primitives: password hashing, API-key generation, and JWTs.

Two different hashing strategies on purpose:
- Passwords use bcrypt — slow and salted, which is what you want for
  low-entropy human-chosen secrets (resists brute force).
- API keys use SHA-256 — fast, which is fine because the keys are long random
  tokens with far too much entropy to brute force.
"""

import hashlib
import secrets
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt

from app.core.config import settings


# --- Passwords ---
def hash_password(password: str) -> str:
    # bcrypt operates on bytes and ignores anything past 72 bytes, so we encode
    # and cap to avoid surprising errors on very long inputs.
    pw = password.encode("utf-8")[:72]
    return bcrypt.hashpw(pw, bcrypt.gensalt()).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    pw = plain_password.encode("utf-8")[:72]
    return bcrypt.checkpw(pw, hashed_password.encode("utf-8"))


# --- API keys ---
def generate_api_key() -> tuple[str, str]:
    """Return (raw_key, hashed_key). We show the raw key to the user once and
    store only the hash."""
    raw_key = secrets.token_urlsafe(32)
    return raw_key, hash_api_key(raw_key)


def hash_api_key(raw_key: str) -> str:
    return hashlib.sha256(raw_key.encode("utf-8")).hexdigest()


# --- JWTs ---
def create_access_token(subject: str) -> str:
    """Create a signed token that proves who the user is until it expires."""
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=settings.access_token_expire_minutes
    )
    payload = {"sub": subject, "exp": expire}
    return jwt.encode(payload, settings.secret_key, algorithm=settings.algorithm)


def decode_access_token(token: str) -> dict:
    """Verify a token's signature and expiry, returning its payload.
    Raises jwt exceptions if the token is invalid or expired."""
    return jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
