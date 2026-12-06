"""Student application creation and its initial history in one write transaction."""

from pathlib import Path
from sqlite3 import SQLITE_CONSTRAINT_UNIQUE, IntegrityError
from typing import Literal

from app.clock import format_utc
from app.data.applications import find_blocking_application_status, insert_application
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


class ApplicationService:
    def __init__(self, path: Path, auth: SignupService) -> None:
        self._path = path
        self._auth = auth

    def check_visible(self, internship_id: int) -> None:
        with read_transaction(self._path) as connection:
            if find_visible(connection, internship_id) is None:
                raise InternshipNotFound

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

        return {
            "application_reference": row["reference"],
            "application_status": row["status"],
            "internship_id": internship_id,
            "internship_title": title,
            "company_name": company_name,
            "submitted_at": row["submitted_at"],
        }
