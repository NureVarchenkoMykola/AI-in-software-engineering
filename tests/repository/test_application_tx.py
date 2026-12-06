import pytest

from app.data.applications import (
    find_blocking_application_status,
    find_owned_application,
    insert_application,
    submit_draft,
)
from app.data.db import initialize_db
from app.data.uow import read_transaction, write_transaction

CREATED = "2026-06-30T12:00:00.000000Z"
SUBMITTED = "2026-06-30T12:00:01.000000Z"
LATER = "2026-06-30T12:00:02.000000Z"


@pytest.fixture
def application_db(tmp_path):
    path = tmp_path / "application-tx.sqlite3"
    initialize_db(path)
    with write_transaction(path) as transaction:
        connection = transaction.connection
        connection.executemany(
            """INSERT INTO user_account (id, email, password_hash, role, created_at)
               VALUES (?, ?, '$argon2id$synthetic', ?, ?)""",
            [
                (1, "one@example.org", "Student", CREATED),
                (2, "two@example.org", "Student", CREATED),
                (3, "three@example.org", "Company Representative", CREATED),
            ],
        )
        connection.execute(
            """INSERT INTO student_profile (student_id, created_at, updated_at)
               VALUES (1, ?, ?), (2, ?, ?)""",
            (CREATED,) * 4,
        )
        connection.execute(
            """INSERT INTO company (id, representative_id, name, created_at)
               VALUES (1, 3, 'Example Company', ?)""",
            (CREATED,),
        )
        connection.execute(
            """INSERT INTO internship (id, company_id, created_at, updated_at)
               VALUES (1, 1, ?, ?)""",
            (CREATED, CREATED),
        )
        draft = insert_application(connection, 1, 1, "Draft", CREATED)
        insert_application(connection, 2, 1, "Submitted", CREATED)
        transaction.commit()
    return path, draft["id"], draft["reference"]


def test_pair_exclusion_and_owner_lookup(application_db):
    path, identifier, reference = application_db
    with read_transaction(path) as connection:
        assert find_owned_application(connection, 1, reference)["id"] == identifier
        assert find_owned_application(connection, 2, reference) is None
        assert find_blocking_application_status(connection, 1, 1) == "Draft"
        assert find_blocking_application_status(connection, 1, 1, exclude_id=identifier) is None
        assert find_blocking_application_status(
            connection, 2, 1, exclude_id=identifier
        ) == "Submitted"


def test_conditional_update_only_submits_owned_draft_once(application_db):
    path, identifier, reference = application_db
    with write_transaction(path) as transaction:
        connection = transaction.connection
        assert submit_draft(connection, 2, identifier, LATER) is None
        assert dict(submit_draft(connection, 1, identifier, SUBMITTED)) == {
            "id": identifier, "reference": reference, "status": "Submitted",
            "submitted_at": SUBMITTED,
        }
        assert submit_draft(connection, 1, identifier, LATER) is None
        transaction.commit()
    with read_transaction(path) as connection:
        row = connection.execute(
            "SELECT reference, created_at, updated_at, submitted_at FROM application WHERE id = ?",
            (identifier,),
        ).fetchone()
        assert tuple(row) == (reference, CREATED, SUBMITTED, SUBMITTED)
