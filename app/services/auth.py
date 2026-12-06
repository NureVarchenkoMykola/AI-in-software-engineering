"""Account credentials, session lifecycle, and local staff provisioning."""

from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path
from sqlite3 import Connection, Error, Row
from threading import Lock
from time import monotonic
from typing import Literal
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from app.clock import KYIV_TIME_ZONE, Clock, format_utc
from app.data import accounts
from app.data.uow import read_transaction, write_transaction
from app.security import (
    hash_password,
    new_session_token,
    normalize_email,
    verify_password,
)

SignupRole = Literal["Student", "Company Representative"]
PRODUCT_ROLES = ("Student", "Company Representative", "Moderator")
STAFF_ROLES = ("Moderator", "System Administrator")
_DUMMY_HASH = (
    "$argon2id$v=19$m=65536,t=3,p=1$AAAAAAAAAAAAAAAAAAAAAA$"
    "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
)


class EmailConflict(Exception):
    """The normalized login key is already registered."""


class ClockUnsafe(Exception):
    """The clock cannot safely issue a session."""


class CommitOutcomeUnknown(Exception):
    """The write may have persisted even though COMMIT was not confirmed."""


class InvalidCredentials(Exception):
    """The supplied credentials are not valid for this operation."""


class AuthRequired(Exception):
    """A current session is required."""


class RoleForbidden(Exception):
    """The authenticated role is not permitted."""


class BootstrapUnavailable(Exception):
    """An administrator has already been provisioned."""


@dataclass(frozen=True, slots=True)
class AuthContext:
    account_id: int
    session_id: int
    role: str


@dataclass(frozen=True, slots=True)
class SignupResult:
    token: str = field(repr=False)
    expires_at: str
    role: str


class SignupService:
    def __init__(self, path: Path, clock: Clock) -> None:
        self._path = path
        self._clock = clock
        self._clock_lock = Lock()
        self._last_sample: tuple[datetime, float] | None = None
        self._clock_unsafe = False

    def _checked_now(self) -> datetime:
        with self._clock_lock:
            if self._clock_unsafe:
                raise ClockUnsafe
            try:
                now = self._clock.now()
                ZoneInfo(KYIV_TIME_ZONE)
            except (ValueError, ZoneInfoNotFoundError) as error:
                self._clock_unsafe = True
                raise ClockUnsafe from error
            elapsed = monotonic()
            if self._last_sample is not None:
                previous, previous_elapsed = self._last_sample
                expected = previous + timedelta(seconds=elapsed - previous_elapsed)
                if expected - now > timedelta(seconds=1):
                    self._clock_unsafe = True
                    raise ClockUnsafe
            self._last_sample = (now, elapsed)
            return now

    @contextmanager
    def _write(self) -> Iterator[Connection]:
        commit_attempted = False
        commit_may_have_completed = False
        try:
            with write_transaction(self._path) as transaction:
                connection = transaction.connection
                yield connection
                commit_attempted = True
                commit_may_have_completed = True
                try:
                    transaction.commit()
                except Error:
                    # A still-active transaction can be rolled back by the UoW.
                    commit_may_have_completed = not connection.in_transaction
                    raise
        except Error as error:
            if commit_attempted and (commit_may_have_completed or getattr(error, "__notes__", ())):
                raise CommitOutcomeUnknown from error
            raise

    def _new_account(
        self, connection: Connection, email: str, encoded: str, role: str, created_at: str
    ) -> int:
        if accounts.email_exists(connection, email):
            raise EmailConflict
        return accounts.insert_account(connection, email, encoded, role, created_at)

    @staticmethod
    def _issue_session(
        connection: Connection, account_id: int, role: str, now: datetime, token: str, digest: bytes
    ) -> SignupResult:
        expires_at = format_utc(now + timedelta(hours=24))
        accounts.insert_session(connection, account_id, digest, format_utc(now), expires_at)
        return SignupResult(token, expires_at, role)

    def signup(
        self, email: str, password: str, role: SignupRole, company_name: str | None
    ) -> SignupResult:
        encoded = hash_password(password)
        token, digest = new_session_token()
        with self._write() as connection:
            now = self._checked_now()
            created_at = format_utc(now)
            account_id = self._new_account(connection, email, encoded, role, created_at)
            if role == "Student":
                accounts.insert_profile(connection, account_id, created_at)
            else:
                assert company_name is not None
                accounts.insert_company(connection, account_id, company_name, created_at)
            result = self._issue_session(connection, account_id, role, now, token, digest)
        return result

    def _verify_credentials(self, email: str, password: str, roles: tuple[str, ...]) -> Row:
        with read_transaction(self._path) as connection:
            account = accounts.find_credentials(connection, email)
        encoded = account["password_hash"] if account is not None else _DUMMY_HASH
        valid = verify_password(encoded, password)
        if not valid or account is None or account["role"] not in roles:
            raise InvalidCredentials
        return account

    @staticmethod
    def _recheck_credentials(connection: Connection, email: str, verified: Row) -> Row:
        current = accounts.find_credentials(connection, email)
        if current is None or tuple(current) != tuple(verified):
            raise InvalidCredentials
        return current

    def login(self, email: str, password: str) -> SignupResult:
        verified = self._verify_credentials(email, password, PRODUCT_ROLES)
        token, digest = new_session_token()
        with self._write() as connection:
            account = self._recheck_credentials(connection, email, verified)
            result = self._issue_session(
                connection, account["id"], account["role"], self._checked_now(), token, digest
            )
        return result

    def _session(self, connection: Connection, digest: bytes) -> tuple[AuthContext, datetime]:
        row = accounts.find_session(connection, digest)
        if row is None or row["revoked_at"] is not None:
            raise AuthRequired
        now = self._checked_now()
        timestamp = format_utc(now)
        if timestamp < row["created_at"]:
            with self._clock_lock:
                self._clock_unsafe = True
            raise ClockUnsafe
        if timestamp >= row["expires_at"]:
            raise AuthRequired
        if row["role"] not in PRODUCT_ROLES:
            raise RoleForbidden
        return AuthContext(row["user_id"], row["id"], row["role"]), now

    def authenticate(self, digest: bytes) -> AuthContext:
        with read_transaction(self._path) as connection:
            context, _ = self._session(connection, digest)
        return context

    def logout(self, digest: bytes) -> None:
        with self._write() as connection:
            context, now = self._session(connection, digest)
            if not accounts.revoke_session(connection, context.session_id, format_utc(now)):
                raise AuthRequired

    def bootstrap(self, email: str, password: str) -> None:
        email = normalize_email(email)
        encoded = self._hash_new_staff_password(password)
        with self._write() as connection:
            if accounts.administrator_exists(connection):
                raise BootstrapUnavailable
            self._new_account(
                connection, email, encoded, "System Administrator", format_utc(self._checked_now())
            )

    def provision_staff(
        self, admin_email: str, admin_password: str, email: str, password: str, role: str
    ) -> None:
        if role not in STAFF_ROLES:
            raise RoleForbidden
        admin_email = normalize_email(admin_email)
        email = normalize_email(email)
        verified = self._verify_credentials(admin_email, admin_password, ("System Administrator",))
        encoded = self._hash_new_staff_password(password)
        with self._write() as connection:
            self._recheck_credentials(connection, admin_email, verified)
            self._new_account(connection, email, encoded, role, format_utc(self._checked_now()))

    @staticmethod
    def _hash_new_staff_password(password: str) -> str:
        if not 15 <= len(password) <= 128:
            raise ValueError("Invalid password length")
        return hash_password(password)

    def purge_sessions(self, admin_email: str, admin_password: str) -> int:
        email = normalize_email(admin_email)
        verified = self._verify_credentials(email, admin_password, ("System Administrator",))
        with self._write() as connection:
            self._recheck_credentials(connection, email, verified)
            cutoff = format_utc(self._checked_now() - timedelta(days=7))
            count = accounts.purge_old_sessions(connection, cutoff)
        return count

    def authorize_database_maintenance(self, admin_email: str, admin_password: str) -> datetime:
        email = normalize_email(admin_email)
        verified = self._verify_credentials(email, admin_password, ("System Administrator",))
        with read_transaction(self._path) as connection:
            self._recheck_credentials(connection, email, verified)
            return self._checked_now()

    def revoke_sessions_after_clock_recovery(self, admin_email: str, admin_password: str) -> int:
        email = normalize_email(admin_email)
        verified = self._verify_credentials(email, admin_password, ("System Administrator",))
        with self._write() as connection:
            self._recheck_credentials(connection, email, verified)
            count = accounts.revoke_active_sessions(connection, format_utc(self._checked_now()))
        return count
