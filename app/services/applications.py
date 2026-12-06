"""Student application creation and submission with atomic status history."""

from pathlib import Path
from sqlite3 import SQLITE_CONSTRAINT_UNIQUE, IntegrityError, Row
from typing import Literal

from app.clock import format_utc
from app.data.applications import (
    find_blocking_application_status,
    find_owned_application,
    insert_application,
    submit_draft,
)
from app.data.history import insert_application_event
from app.data.internships import find_visible
from app.data.uow import read_transaction
from app.domain import ApplyBlockReason, apply_block_reason, deadline_expired
from app.services.auth import RoleForbidden, SignupService
from app.services.internships import InternshipNotFound

InitialApplicationStatus = Literal["Draft", "Submitted"]


class ApplyConflict(Exception):
    def __init__(self, reason: ApplyBlockReason) -> None:
        self.reason = reason


class ApplicationNotFound(Exception):
    """The reference is absent from the student's applications."""


class ApplicationStateConflict(Exception):
    def __init__(self, *, stale: bool = False) -> None:
        self.stale = stale


def _representation(row: Row, internship_id: int, title: str, company_name: str) -> dict[str, object]:
    return {
        "application_reference": row["reference"],
        "application_status": row["status"],
        "internship_id": internship_id,
        "internship_title": title,
        "company_name": company_name,
        "submitted_at": row["submitted_at"],
    }


class ApplicationService:
    def __init__(self, path: Path, auth: SignupService) -> None:
        self._path = path
        self._auth = auth

    def check_visible(self, internship_id: int) -> None:
        with read_transaction(self._path) as connection:
            if find_visible(connection, internship_id) is None:
                raise InternshipNotFound

    def check_owned(self, student_id: int, reference: str) -> None:
        with read_transaction(self._path) as connection:
            if find_owned_application(connection, student_id, reference) is None:
                raise ApplicationNotFound

    def submit(
        self, digest: bytes, reference: str, expected_status: str, target_status: str
    ) -> dict[str, object]:
        with self._auth._write() as connection:
            student, now = self._auth._session(connection, digest)
            if student.role != "Student":
                raise RoleForbidden
            current = find_owned_application(connection, student.account_id, reference)
            if current is None:
                raise ApplicationNotFound
            if current["status"] != expected_status:
                raise ApplicationStateConflict(stale=True)
            if expected_status != "Draft" or target_status != "Submitted":
                raise ApplicationStateConflict

            internship_id = current["internship_id"]
            found = find_visible(connection, internship_id)
            if found is None:
                raise ApplicationStateConflict
            internship, company_name = found
            deadline = internship.editable.deadline
            if internship.status == "Published" and deadline is None:
                raise RuntimeError("Published internship has no deadline")
            expired = deadline_expired(deadline, now)
            blocking = find_blocking_application_status(
                connection, student.account_id, internship_id, exclude_id=current["id"]
            )
            reason = apply_block_reason(internship.status, expired, blocking)
            if reason is not None:
                raise ApplyConflict(reason)
            title = internship.editable.title
            if not title:
                raise RuntimeError("Published internship has no title")

            timestamp = format_utc(now)
            updated = submit_draft(connection, student.account_id, current["id"], timestamp)
            if updated is None:
                raise ApplicationStateConflict(stale=True)
            insert_application_event(connection, current["id"], "Draft", "Submitted", timestamp, student.role)
        return _representation(updated, internship_id, title, company_name)

    def create(
        self, digest: bytes, internship_id: int, initial_status: InitialApplicationStatus
    ) -> dict[str, object]:
        with self._auth._write() as connection:
            student, now = self._auth._session(connection, digest)
            if student.role != "Student":
                raise RoleForbidden
            found = find_visible(connection, internship_id)
            if found is None:
                raise InternshipNotFound
            internship, company_name = found
            deadline = internship.editable.deadline
            if internship.status == "Published" and deadline is None:
                raise RuntimeError("Published internship has no deadline")
            expired = deadline_expired(deadline, now)
            blocking = find_blocking_application_status(connection, student.account_id, internship_id)
            reason = apply_block_reason(internship.status, expired, blocking)
            if reason is not None:
                raise ApplyConflict(reason)
            title = internship.editable.title
            if not title:
                raise RuntimeError("Published internship has no title")

            timestamp = format_utc(now)
            try:
                row = insert_application(
                    connection, student.account_id, internship_id, initial_status, timestamp
                )
            except IntegrityError as error:
                # Only a confirmed blocking pair can turn a storage conflict into a 409.
                if error.sqlite_errorcode == SQLITE_CONSTRAINT_UNIQUE:
                    blocking = find_blocking_application_status(
                        connection, student.account_id, internship_id
                    )
                    reason = apply_block_reason(internship.status, expired, blocking)
                    if reason is not None:
                        raise ApplyConflict(reason) from error
                raise
            insert_application_event(connection, row["id"], None, initial_status, timestamp, student.role)

        return _representation(row, internship_id, title, company_name)
