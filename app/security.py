"""Password and opaque session token primitives."""

from hashlib import sha256
from secrets import token_urlsafe
from threading import BoundedSemaphore

from argon2 import PasswordHasher, Type
from argon2.exceptions import VerifyMismatchError
from email_validator import EmailNotValidError, validate_email

_PASSWORD_HASHER = PasswordHasher(
    time_cost=3, memory_cost=65_536, parallelism=1, hash_len=32, salt_len=16, type=Type.ID
)
_HASH_SLOTS = BoundedSemaphore(2)


def hash_password(password: str) -> str:
    with _HASH_SLOTS:
        return _PASSWORD_HASHER.hash(password)


def verify_password(encoded: str, password: str) -> bool:
    with _HASH_SLOTS:
        try:
            return _PASSWORD_HASHER.verify(encoded, password)
        except VerifyMismatchError:
            return False


def normalize_email(value: str) -> str:
    normalized = value.strip().lower()
    if not 1 <= len(normalized) <= 254:
        raise ValueError("Invalid email length")
    try:
        normalized.encode("utf-8")
        validate_email(normalized, check_deliverability=False)
    except (EmailNotValidError, UnicodeError) as error:
        raise ValueError("Invalid email") from error
    return normalized


def token_digest(token: str) -> bytes:
    return sha256(token.encode("ascii")).digest()


def new_session_token() -> tuple[str, bytes]:
    token = token_urlsafe(32)
    return token, token_digest(token)
