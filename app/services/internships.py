"""Manage a company's own internship proposals."""

from dataclasses import asdict, replace
from datetime import datetime
from pathlib import Path
from sqlite3 import Connection

from app.clock import format_utc
from app.data import internships
from app.data.history import insert_initial_internship_event
from app.data.internships import Internship, InternshipFields
from app.data.uow import read_transaction
from app.services.auth import RoleForbidden, SignupService


class InternshipNotFound(Exception):
    """The internship is missing or belongs to another company."""


class InternshipStateConflict(Exception):
    """The current state disallows edits."""


def management_projection(internship: Internship, company_name: str) -> dict[str, object]:
    editable = asdict(internship.editable)
    status = internship.status
    actions = []
    if status in ("Draft", "Rejected"):
        actions.append("edit")
        complete = all(value is not None for value in editable.values()) and bool(
            internship.editable.technology_stack
        )
        corrected = (
            status == "Draft"
            or internship.last_rejected_snapshot is not None
            and editable != internship.last_rejected_snapshot
        )
        if complete and corrected:
            actions.append("send_for_review")
    elif status == "Published":
        actions.append("close")
    actions.append("applications")
    result = {
        "internship_id": internship.internship_id, "company_id": internship.company_id,
        "company_name": company_name, "status": status, **editable, "allowed_actions": actions,
    }
    if status == "Rejected":
        result["last_rejection_comment"] = internship.last_rejection_comment
    return result


class InternshipService:
    def __init__(self, path: Path, auth: SignupService) -> None:
        self._path = path
        self._auth = auth

    def _company_session(self, connection: Connection, digest: bytes) -> tuple[int, str, datetime]:
        context, now = self._auth._session(connection, digest)
        if context.role != "Company Representative":
            raise RoleForbidden
        company = internships.company_for_account(connection, context.account_id)
        if company is None:
            raise RuntimeError("Company representative has no company")
        return company["id"], company["name"], now

    @staticmethod
    def _owned(connection: Connection, company_id: int, internship_id: int) -> Internship:
        internship = internships.find_owned(connection, company_id, internship_id)
        if internship is None:
            raise InternshipNotFound
        return internship

    def list(self, digest: bytes) -> list[dict[str, object]]:
        with read_transaction(self._path) as connection:
            company_id, name, _ = self._company_session(connection, digest)
            return [management_projection(item, name) for item in internships.list_owned(
                connection, company_id
            )]

    def get(self, digest: bytes, internship_id: int) -> dict[str, object]:
        with read_transaction(self._path) as connection:
            company_id, name, _ = self._company_session(connection, digest)
            return management_projection(self._owned(connection, company_id, internship_id), name)

    def create(self, digest: bytes, editable: InternshipFields) -> dict[str, object]:
        with self._auth._write() as connection:
            company_id, name, now = self._company_session(connection, digest)
            timestamp = format_utc(now)
            draft = internships.insert_draft(connection, company_id, editable, timestamp)
            insert_initial_internship_event(connection, draft.internship_id, timestamp)
        return management_projection(draft, name)

    def patch(
        self, digest: bytes, internship_id: int, changes: dict[str, object]
    ) -> dict[str, object]:
        try:
            with self._auth._write() as connection:
                company_id, name, now = self._company_session(connection, digest)
                current = self._owned(connection, company_id, internship_id)
                if current.status not in ("Draft", "Rejected"):
                    raise InternshipStateConflict
                editable = replace(current.editable, **changes)
                if editable == current.editable:
                    raise _Unchanged(management_projection(current, name))
                internships.update_owned(connection, current, editable, format_utc(now))
        except _Unchanged as unchanged:
            return unchanged.projection
        return management_projection(replace(current, editable=editable), name)


class _Unchanged(Exception):
    """Leave the write transaction without committing a no-op."""

    def __init__(self, projection: dict[str, object]) -> None:
        self.projection = projection
