"""Student application creation and submission with atomic status history."""

import json
from pathlib import Path
from sqlite3 import SQLITE_CONSTRAINT_UNIQUE, Connection, IntegrityError, Row
from typing import Literal

from app.clock import format_utc
from app.data.applications import (
    find_blocking_application_status,
    find_candidate,
    find_owned_application,
    insert_application,
    list_candidate_profiles,
    list_owned_applications,
    submit_draft,
    transition_candidate,
    withdraw_application,
)
from app.data.history import insert_application_event, list_application_events
from app.data.internships import company_for_account, find_owned, find_visible
from app.data.notifications import insert_accepted_notification
from app.data.uow import read_transaction
from app.domain import ApplyBlockReason, apply_block_reason, deadline_expired
from app.services.auth import AuthContext, RoleForbidden, SignupService
from app.services.internships import InternshipNotFound

InitialApplicationStatus = Literal["Draft", "Submitted"]
_COMPANY_TRANSITIONS = {
    ("Submitted", "Under Review"),
    ("Under Review", "Interview"),
    ("Under Review", "Rejected"),
    ("Interview", "Accepted"),
    ("Interview", "Rejected"),
}


class ApplyConflict(Exception):
    def __init__(self, reason: ApplyBlockReason) -> None:
        self.reason = reason


class ApplicationNotFound(Exception):
    """The reference is absent from the student's applications."""


class CandidateInputInvalid(Exception):
    """A scoped list request contains query parameters or a body."""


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


def _candidate_representation(row: Row) -> dict[str, object]:
    return {
        "full_name": row["full_name"],
        "application_reference": row["application_reference"],
        "application_status": row["application_status"],
        "skills": json.loads(row["skills"]),
        "interests": json.loads(row["interests"]),
        "contact_email": row["contact_email"],
        "phone_number": row["phone_number"],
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

    @staticmethod
    def _owned(connection: Connection, student_id: int, reference: str) -> Row:
        row = find_owned_application(connection, student_id, reference)
        if row is None:
            raise ApplicationNotFound
        return row

    def list_own(self, digest: bytes, internship_id: int | None) -> list[dict[str, object]]:
        with read_transaction(self._path) as connection:
            student, _ = self._auth._session(connection, digest)
            if student.role != "Student":
                raise RoleForbidden
            return [
                _representation(row, row["internship_id"], row["title"], row["company_name"])
                for row in list_owned_applications(connection, student.account_id, internship_id)
            ]

    @staticmethod
    def _check_company_internship(
        connection: Connection, representative: AuthContext, internship_id: int,
    ) -> None:
        if representative.role != "Company Representative":
            raise RoleForbidden
        company = company_for_account(connection, representative.account_id)
        if company is None:
            raise RuntimeError("Company representative has no company")
        if find_owned(connection, company["id"], internship_id) is None:
            raise InternshipNotFound

    @staticmethod
    def _candidate(connection: Connection, internship_id: int, reference: str) -> Row:
        row = find_candidate(connection, internship_id, reference)
        if row is None:
            raise ApplicationNotFound
        return row

    def check_candidate(self, digest: bytes, internship_id: int, reference: str) -> None:
        with read_transaction(self._path) as connection:
            representative, _ = self._auth._session(connection, digest)
            self._check_company_internship(connection, representative, internship_id)
            self._candidate(connection, internship_id, reference)

    def command_candidate(
        self, digest: bytes, internship_id: int, reference: str,
        expected_status: str, target_status: str,
    ) -> dict[str, object]:
        with self._auth._write() as connection:
            representative, now = self._auth._session(connection, digest)
            self._check_company_internship(connection, representative, internship_id)
            row = self._candidate(connection, internship_id, reference)
            if row["application_status"] != expected_status:
                raise ApplicationStateConflict(stale=True)
            if (expected_status, target_status) not in _COMPANY_TRANSITIONS:
                raise ApplicationStateConflict
            timestamp = format_utc(now)
            application_id = row["application_id"]
            if not transition_candidate(
                connection, internship_id, application_id, expected_status, target_status, timestamp,
            ):
                raise ApplicationStateConflict(stale=True)
            insert_application_event(
                connection, application_id, expected_status, target_status, timestamp, representative.role,
            )
            if target_status == "Accepted":
                insert_accepted_notification(connection, application_id, timestamp)
            result = _candidate_representation(row)
            result["application_status"] = target_status
        return result

    def list_candidates(
        self, digest: bytes, internship_id: int, *, unexpected_input: bool,
    ) -> dict[str, list[dict[str, object]]]:
        with read_transaction(self._path) as connection:
            representative, _ = self._auth._session(connection, digest)
            self._check_company_internship(connection, representative, internship_id)
            if unexpected_input:
                raise CandidateInputInvalid

            candidates = []
            withdrawn_history = []
            for row in list_candidate_profiles(connection, internship_id):
                candidate = _candidate_representation(row)
                if row["application_status"] == "Withdrawn":
                    withdrawn_history.append(candidate)
                else:
                    candidates.append(candidate)
            return {"candidates": candidates, "withdrawn_history": withdrawn_history}

    def details(self, digest: bytes, reference: str, *, resume: bool) -> dict[str, object]:
        with read_transaction(self._path) as connection:
            student, now = self._auth._session(connection, digest)
            if student.role != "Student":
                raise RoleForbidden
            row = self._owned(connection, student.account_id, reference)
            reason: ApplyBlockReason | Literal["NOT_DRAFT"] | None
            if row["status"] == "Draft":
                if row["internship_status"] == "Published" and row["deadline"] is None:
                    raise RuntimeError("Published internship has no deadline")
                blocking = find_blocking_application_status(
                    connection, student.account_id, row["internship_id"], exclude_id=row["id"]
                )
                reason = apply_block_reason(
                    row["internship_status"], deadline_expired(row["deadline"], now), blocking
                )
            else:
                if resume:
                    raise ApplicationStateConflict
                reason = "NOT_DRAFT"
            history = [dict(event) for event in list_application_events(connection, row["id"])]
            return _representation(row, row["internship_id"], row["title"], row["company_name"]) | {
                "history": history, "can_submit": reason is None, "submit_block_reason": reason,
            }

    def save_draft(self, digest: bytes, reference: str) -> dict[str, object]:
        with read_transaction(self._path) as connection:
            student, _ = self._auth._session(connection, digest)
            if student.role != "Student":
                raise RoleForbidden
            row = self._owned(connection, student.account_id, reference)
            if row["status"] != "Draft":
                raise ApplicationStateConflict
            return _representation(row, row["internship_id"], row["title"], row["company_name"])

    def withdraw(self, digest: bytes, reference: str, expected_status: str) -> dict[str, object]:
        with self._auth._write() as connection:
            student, now = self._auth._session(connection, digest)
            if student.role != "Student":
                raise RoleForbidden
            current = self._owned(connection, student.account_id, reference)
            if current["status"] != expected_status:
                raise ApplicationStateConflict(stale=True)
            if expected_status not in ("Submitted", "Under Review", "Interview"):
                raise ApplicationStateConflict
            timestamp = format_utc(now)
            updated = withdraw_application(
                connection, student.account_id, current["id"], expected_status, timestamp
            )
            if updated is None:
                raise ApplicationStateConflict(stale=True)
            insert_application_event(
                connection, current["id"], expected_status, "Withdrawn", timestamp, student.role
            )
        return _representation(
            updated, current["internship_id"], current["title"], current["company_name"]
        )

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
