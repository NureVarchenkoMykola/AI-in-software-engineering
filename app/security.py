"""Password and opaque session token primitives."""

from hashlib import sha256
from secrets import token_urlsafe
from threading import BoundedSemaphore

from argon2 import PasswordHasher, Type

_PASSWORD_HASHER = PasswordHasher(
    time_cost=3, memory_cost=65_536, parallelism=1, hash_len=32, salt_len=16, type=Type.ID
)
_HASH_SLOTS = BoundedSemaphore(2)


def hash_password(password: str) -> str:
    with _HASH_SLOTS:
        return _PASSWORD_HASHER.hash(password)


def new_session_token() -> tuple[str, bytes]:
    token = token_urlsafe(32)
    return token, sha256(token.encode("ascii")).digest()
