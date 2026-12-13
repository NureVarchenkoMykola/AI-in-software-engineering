"""Manage a company's own internship proposals."""

from dataclasses import asdict, replace
from datetime import datetime
from pathlib import Path
from sqlite3 import Connection

from app.clock import format_utc
from app.data import internships
from app.data.applications import find_blocking_application_status
from app.data.history import (
    insert_initial_internship_event,
    insert_internship_event,
    review_cycle_count,
)
from app.data.internships import Internship, InternshipFields
from app.data.uow import read_transaction
from app.domain import (
    CatalogueFilters,
    CataloguePredicateInput,
    apply_block_reason,
    deadline_expired,
    matches_company_id,
    matches_work_format,
)
from app.services.auth import RoleForbidden, SignupService


class InternshipNotFound(Exception):
    """The internship is missing or belongs to another company."""


class InternshipStateConflict(Exception):
    """The current state disallows edits."""


class CompanyCommandConflict(Exception):
    def __init__(self, code: str, missing: tuple[str, ...] = ()) -> None:
        self.code = code
        self.missing = missing


class StaleReview(Exception):
    """The requested cycle exists, but is no longer pending."""


def _missing_fields(editable: dict[str, object]) -> tuple[str, ...]:
    return tuple(
        name for name, value in editable.items()
        if value is None or (name == "technology_stack" and not value)
    )


def management_projection(internship: Internship, company_name: str) -> dict[str, object]:
    editable = asdict(internship.editable)
    status = internship.status
    actions = []
    if status in ("Draft", "Rejected"):
        actions.append("edit")
        complete = not _missing_fields(editable)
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


def _review_projection(internship: Internship, company_name: str) -> dict[str, object]:
    if internship.review_revision < 1:
        raise RuntimeError("Pending internship has no review cycle")
    return {
        "internship_id": internship.internship_id, "company_name": company_name,
        "status": internship.status, "review_revision": internship.review_revision,
        **asdict(internship.editable),
    }


def _catalogue_projection(
    item: Internship, company: str, *, expired: bool
) -> dict[str, object]:
    fields = item.editable
    return {
        "internship_id": item.internship_id, "company_id": item.company_id,
        "company_name": company, "status": item.status, "deadline_expired": expired,
        "title": fields.title, "technology_stack": fields.technology_stack, "location": fields.location,
        "work_format": fields.work_format, "deadline": fields.deadline,
    }


def _matches_catalogue(item: Internship, filters: CatalogueFilters) -> bool:
    fields = item.editable
    record = CataloguePredicateInput(item.company_id, fields.work_format)
    return (
        matches_company_id(record, filters.company_id)
        and matches_work_format(record, filters.work_format)
        and (not filters.q or any(
            filters.q in value.casefold()
            for value in (fields.title, fields.description, fields.requirements) if value is not None
        ))
        and (filters.direction is None or (
            fields.direction is not None and filters.direction == fields.direction.strip().casefold()
        ))
        and (filters.technology is None or any(
            filters.technology == technology.strip().casefold()
            for technology in fields.technology_stack
        ))
    )


class InternshipService:
    def __init__(self, path: Path, auth: SignupService) -> None:
        self._path = path
        self._auth = auth

    def catalogue(self, digest: bytes, filters: CatalogueFilters) -> list[dict[str, object]]:
        with read_transaction(self._path) as connection:
            context, now = self._auth._session(connection, digest)
            if context.role != "Student" and filters != CatalogueFilters():
                raise RoleForbidden
            return [
                _catalogue_projection(item, company, expired=deadline_expired(item.editable.deadline, now))
                for item, company in internships.list_published(connection)
                if _matches_catalogue(item, filters)
            ]

    def public_detail(self, digest: bytes, internship_id: int) -> dict[str, object]:
        with read_transaction(self._path) as connection:
            context, now = self._auth._session(connection, digest)
            found = internships.find_visible(connection, internship_id)
            if found is None:
                raise InternshipNotFound
            item, company = found
            fields = item.editable
            expired = deadline_expired(fields.deadline, now)
            result = _catalogue_projection(item, company, expired=expired)
            result.update(
                direction=fields.direction,
                description=fields.description,
                responsibilities=fields.responsibilities,
                requirements=fields.requirements,
                places=fields.places,
                duration=fields.duration,
                mentor_contact=fields.mentor_contact,
            )
            if context.role == "Student":
                if item.status == "Published" and fields.deadline is None:
                    raise RuntimeError("Published internship has no deadline")
                blocking = None
                if item.status == "Published" and not expired:
                    blocking = find_blocking_application_status(
                        connection, context.account_id, internship_id
                    )
                reason = apply_block_reason(item.status, expired, blocking)
                result.update(can_apply=reason is None, apply_block_reason=reason)
            return result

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

    def list_company_internships(self, digest: bytes) -> list[dict[str, object]]:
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

    @staticmethod
    def _checked_cycle_count(connection: Connection, current: Internship) -> int:
        cycles = review_cycle_count(connection, current.internship_id)
        if cycles != current.review_revision or (current.status == "Pending Review" and cycles == 0):
            raise RuntimeError("Inconsistent internship review history")
        return cycles

    def _moderator_session(self, connection: Connection, digest: bytes) -> datetime:
        context, now = self._auth._session(connection, digest)
        if context.role != "Moderator":
            raise RoleForbidden
        return now

    def company_command(
        self, digest: bytes, internship_id: int, action: str, expected_status: str
    ) -> dict[str, object]:
        with self._auth._write() as connection:
            company_id, name, now = self._company_session(connection, digest)
            current = self._owned(connection, company_id, internship_id)
            if current.status != expected_status:
                raise CompanyCommandConflict("STALE_STATE")
            if action == "send_for_review" and current.status in ("Draft", "Rejected"):
                editable = asdict(current.editable)
                missing = _missing_fields(editable)
                if missing:
                    raise CompanyCommandConflict("INCOMPLETE_DRAFT", missing)
                if current.status == "Rejected":
                    if current.last_rejected_snapshot is None:
                        raise RuntimeError("Rejected internship has no snapshot")
                    if editable == current.last_rejected_snapshot:
                        raise CompanyCommandConflict("NO_CORRECTIONS")
                self._checked_cycle_count(connection, current)
                target = "Pending Review"
            elif action == "close" and current.status == "Published":
                target = "Closed"
            else:
                raise CompanyCommandConflict("STATE_CONFLICT")
            timestamp = format_utc(now)
            if internships.transition(connection, current, target, timestamp) != 1:
                raise RuntimeError("Internship transition did not update one row")
            insert_internship_event(
                connection, internship_id, current.status, target, timestamp, "Company Representative"
            )
        return management_projection(replace(current, status=target), name)

    def moderation_queue(self, digest: bytes) -> list[dict[str, object]]:
        with read_transaction(self._path) as connection:
            self._moderator_session(connection, digest)
            return [_review_projection(item, name) for item, name in internships.list_pending(connection)]

    def moderation_detail(self, digest: bytes, internship_id: int) -> dict[str, object]:
        with read_transaction(self._path) as connection:
            self._moderator_session(connection, digest)
            found = internships.find_for_review(connection, internship_id)
            if found is None or found[0].status != "Pending Review":
                raise InternshipNotFound
            return _review_projection(*found)

    def moderate(
        self, digest: bytes, internship_id: int, revision: int, action: str, comment: str | None
    ) -> dict[str, object]:
        with self._auth._write() as connection:
            now = self._moderator_session(connection, digest)
            found = internships.find_for_review(connection, internship_id)
            if found is None:
                raise InternshipNotFound
            current, _ = found
            cycles = self._checked_cycle_count(connection, current)
            if revision > cycles:
                raise InternshipNotFound
            if current.status != "Pending Review" or (
                action != "reject" and revision != current.review_revision
            ):
                raise StaleReview
            target = "Published" if action == "approve" else "Rejected"
            timestamp = format_utc(now)
            if internships.transition(
                connection, current, target, timestamp, rejection_comment=comment
            ) != 1:
                raise RuntimeError("Moderation transition did not update one row")
            insert_internship_event(
                connection, internship_id, current.status, target, timestamp, "Moderator"
            )
        return {"internship_id": internship_id, "action": action, "resulting_status": target}


class _Unchanged(Exception):
    """Leave the write transaction without committing a no-op."""

    def __init__(self, projection: dict[str, object]) -> None:
        self.projection = projection
