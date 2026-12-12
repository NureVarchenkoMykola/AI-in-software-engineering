"""Own-profile queries and transactional merge."""

from dataclasses import replace
from datetime import datetime
from pathlib import Path
from sqlite3 import Connection, Error

from app.clock import format_utc
from app.data.profiles import StudentProfile, load_profile, update_profile
from app.data.uow import read_transaction, write_transaction
from app.services.auth import CommitOutcomeUnknown, RoleForbidden, SignupService


class ProfileIncomplete(Exception):
    """The resulting profile is missing the required name or group."""


class ProfileService:
    def __init__(self, path: Path, auth: SignupService) -> None:
        self._path = path
        self._auth = auth

    def _student_session(self, connection: Connection, digest: bytes) -> tuple[int, datetime]:
        context, now = self._auth._session(connection, digest)
        if context.role != "Student":
            raise RoleForbidden
        return context.account_id, now

    def get(self, digest: bytes) -> StudentProfile:
        with read_transaction(self._path) as connection:
            student_id, _ = self._student_session(connection, digest)
            return load_profile(connection, student_id)

    def patch(self, digest: bytes, changes: dict[str, object]) -> StudentProfile:
        commit_started = False
        outcome_unknown = False
        try:
            with write_transaction(self._path) as transaction:
                connection = transaction.connection
                student_id, now = self._student_session(connection, digest)
                current = load_profile(connection, student_id)
                result = replace(current, **changes)
                incomplete = not result.full_name or not result.academic_group
                initial_phone_only = (
                    changes.keys() == {"phone_number"}
                    and current.full_name is None
                    and current.academic_group is None
                    and current.phone_number is None
                    and result.phone_number is not None
                )
                if incomplete and not initial_phone_only:
                    raise ProfileIncomplete
                if result == current:
                    return current
                update_profile(connection, student_id, result, format_utc(now))
                commit_started = True
                outcome_unknown = True
                try:
                    transaction.commit()
                except Error:
                    outcome_unknown = not connection.in_transaction
                    raise
            if incomplete:
                raise ProfileIncomplete
        except Error as error:
            if commit_started and (outcome_unknown or getattr(error, "__notes__", ())):
                raise CommitOutcomeUnknown from error
            raise
        return result
