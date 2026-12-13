"""Company-scoped internship persistence."""

import json
from dataclasses import asdict, astuple, dataclass, fields
from sqlite3 import Connection, Row


@dataclass(frozen=True, slots=True)
class InternshipFields:
    title: str | None
    direction: str | None
    technology_stack: list[str]
    description: str | None
    responsibilities: str | None
    requirements: str | None
    places: int | None
    location: str | None
    work_format: str | None
    duration: str | None
    mentor_contact: str | None
    deadline: str | None


@dataclass(frozen=True, slots=True)
class Internship:
    internship_id: int
    company_id: int
    status: str
    editable: InternshipFields
    last_rejection_comment: str | None
    last_rejected_snapshot: dict[str, object] | None
    review_revision: int


def _from_row(row: Row) -> Internship:
    values = {field.name: row[field.name] for field in fields(InternshipFields)}
    values["technology_stack"] = json.loads(values["technology_stack"])
    snapshot = row["last_rejected_snapshot"]
    return Internship(
        row["id"], row["company_id"], row["status"], InternshipFields(**values),
        row["last_rejection_comment"], json.loads(snapshot) if snapshot is not None else None,
        row["review_revision"],
    )


def company_for_account(connection: Connection, account_id: int) -> Row | None:
    return connection.execute(
        "SELECT id, name FROM company WHERE representative_id = ?", (account_id,)
    ).fetchone()


def list_owned(connection: Connection, company_id: int) -> list[Internship]:
    rows = connection.execute(
        "SELECT * FROM internship WHERE company_id = ? ORDER BY id", (company_id,)
    )
    return [_from_row(row) for row in rows]


def find_owned(connection: Connection, company_id: int, internship_id: int) -> Internship | None:
    row = connection.execute(
        "SELECT * FROM internship WHERE company_id = ? AND id = ?", (company_id, internship_id)
    ).fetchone()
    return _from_row(row) if row is not None else None


def _parameters(editable: InternshipFields) -> tuple[object, ...]:
    title, direction, stack, *remaining = astuple(editable)
    return title, direction, json.dumps(stack, ensure_ascii=False), *remaining


def insert_draft(
    connection: Connection, company_id: int, editable: InternshipFields, timestamp: str
) -> Internship:
    title, *remaining = _parameters(editable)
    if isinstance(title, str):
        title = title.replace("\u0027", "\u2019")
    row = connection.execute(
        """INSERT INTO internship
           (company_id, title, direction, technology_stack, description, responsibilities,
            requirements, places, location, work_format, duration, mentor_contact, deadline,
            created_at, updated_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?) RETURNING *""",
        (company_id, title, *remaining, timestamp, timestamp),
    ).fetchone()
    return _from_row(row)


def update_owned(
    connection: Connection, current: Internship, editable: InternshipFields, timestamp: str
) -> None:
    connection.execute(
        """UPDATE internship
           SET title = ?, direction = ?, technology_stack = ?, description = ?,
               responsibilities = ?, requirements = ?, places = ?, location = ?,
               work_format = ?, duration = ?, mentor_contact = ?, deadline = ?, updated_at = ?
           WHERE company_id = ? AND id = ?""",
        (*_parameters(editable), timestamp, current.company_id, current.internship_id),
    )


def find_for_review(connection: Connection, internship_id: int) -> tuple[Internship, str] | None:
    row = connection.execute(
        """SELECT internship.*, company.name AS company_name
           FROM internship JOIN company ON company.id = internship.company_id
           WHERE internship.id = ?""",
        (internship_id,),
    ).fetchone()
    return (_from_row(row), row["company_name"]) if row is not None else None


def list_pending(connection: Connection) -> list[tuple[Internship, str]]:
    rows = connection.execute(
        """SELECT internship.*, company.name AS company_name
           FROM internship JOIN company ON company.id = internship.company_id
           WHERE internship.status = 'Pending Review' ORDER BY internship.id"""
    )
    return [(_from_row(row), row["company_name"]) for row in rows]


def list_published(connection: Connection) -> list[tuple[Internship, str]]:
    rows = connection.execute(
        """SELECT internship.*, company.name AS company_name
           FROM internship JOIN company ON company.id = internship.company_id
           WHERE internship.status = 'Published' ORDER BY internship.id"""
    )
    return [(_from_row(row), row["company_name"]) for row in rows]


def find_visible(connection: Connection, internship_id: int) -> tuple[Internship, str] | None:
    row = connection.execute(
        """SELECT internship.*, company.name AS company_name
           FROM internship JOIN company ON company.id = internship.company_id
           WHERE internship.id = ? AND internship.status IN ('Published', 'Closed')""",
        (internship_id,),
    ).fetchone()
    return (_from_row(row), row["company_name"]) if row is not None else None


def transition(
    connection: Connection, current: Internship, target: str, timestamp: str,
    *, rejection_comment: str | None = None,
) -> int:
    snapshot = None
    if target == "Rejected":
        snapshot = json.dumps(asdict(current.editable), ensure_ascii=False)
    return connection.execute(
        """UPDATE internship
           SET status = ?, updated_at = ?, review_revision = review_revision + ?,
               last_rejected_snapshot = CASE WHEN ? = 'Rejected' THEN ? ELSE last_rejected_snapshot END,
               last_rejection_comment = CASE WHEN ? = 'Rejected' THEN ? ELSE last_rejection_comment END
           WHERE id = ? AND company_id = ? AND status = ? AND review_revision = ?""",
        (
            target, timestamp, int(target == "Pending Review"), target, snapshot,
            target, rejection_comment, current.internship_id, current.company_id,
            current.status, current.review_revision,
        ),
    ).rowcount
