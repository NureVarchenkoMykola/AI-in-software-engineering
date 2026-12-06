from test_application_tx import CREATED, LATER
from test_application_tx import application_db as application_db

from app.data.applications import withdraw_application
from app.data.uow import read_transaction, write_transaction


def test_withdraw_repository_checks_owner_expected_state_and_allowed_sources(application_db):
    path, draft_id, _ = application_db
    with write_transaction(path) as transaction:
        connection = transaction.connection
        submitted = connection.execute(
            "SELECT id, reference FROM application WHERE student_id = ?", (2,),
        ).fetchone()
        assert withdraw_application(connection, 1, draft_id, "Draft", LATER) is None
        assert withdraw_application(connection, 1, submitted["id"], "Submitted", LATER) is None
        assert withdraw_application(connection, 2, submitted["id"], "Interview", LATER) is None
        updated = withdraw_application(connection, 2, submitted["id"], "Submitted", LATER)
        assert dict(updated) == {
            "id": submitted["id"], "reference": submitted["reference"],
            "status": "Withdrawn", "submitted_at": CREATED,
        }
        assert withdraw_application(connection, 2, submitted["id"], "Withdrawn", LATER) is None
        transaction.commit()
    with read_transaction(path) as connection:
        rows = connection.execute("SELECT status, updated_at FROM application ORDER BY id").fetchall()
        assert [tuple(row) for row in rows] == [("Draft", CREATED), ("Withdrawn", LATER)]
