"""Atomic public signup, including the first session."""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path
from sqlite3 import Error
from threading import Lock
from time import monotonic
from typing import Literal
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from app.clock import KYIV_TIME_ZONE, Clock, format_utc
from app.data import accounts
from app.data.uow import write_transaction
from app.security import hash_password, new_session_token

SignupRole = Literal["Student", "Company Representative"]


class EmailConflict(Exception):
    """The normalized login key is already registered."""


class ClockUnsafe(Exception):
    """The clock cannot safely issue a session."""


class CommitOutcomeUnknown(Exception):
    """The write may have persisted even though COMMIT was not confirmed."""


@dataclass(frozen=True, slots=True)
class SignupResult:
    token: str = field(repr=False)
    expires_at: str
    role: SignupRole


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

    def signup(
        self, email: str, password: str, role: SignupRole, company_name: str | None
    ) -> SignupResult:
        password_hash = hash_password(password)
        token, digest = new_session_token()
        commit_attempted = False
        commit_may_have_completed = False
        try:
            with write_transaction(self._path) as transaction:
                connection = transaction.connection
                if accounts.email_exists(connection, email):
                    raise EmailConflict
                now = self._checked_now()
                created_at = format_utc(now)
                expires_at = format_utc(now + timedelta(hours=24))
                account_id = accounts.insert_account(connection, email, password_hash, role, created_at)
                if role == "Student":
                    accounts.insert_profile(connection, account_id, created_at)
                else:
                    assert company_name is not None
                    accounts.insert_company(connection, account_id, company_name, created_at)
                accounts.insert_session(connection, account_id, digest, created_at, expires_at)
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
        return SignupResult(token, expires_at, role)
