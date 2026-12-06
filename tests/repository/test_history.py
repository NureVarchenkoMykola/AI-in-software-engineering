from test_application_tx import CREATED, LATER, SUBMITTED
from test_application_tx import application_db as application_db

from app.data.applications import list_owned_applications
from app.data.history import insert_application_event, list_application_events
from app.data.uow import read_transaction, write_transaction


def test_history_orders_by_timestamp_then_committed_id_and_scopes_application(application_db):
    path, identifier, _ = application_db
    with write_transaction(path) as transaction:
        connection = transaction.connection
        other = list_owned_applications(connection, 2)[0]
        other_id = connection.execute(
            "SELECT id FROM application WHERE reference = ?", (other["reference"],),
        ).fetchone()["id"]
        insert_application_event(connection, identifier, None, "Draft", CREATED, "Student")
        insert_application_event(connection, identifier, "Draft", "Submitted", LATER, "Student")
        insert_application_event(
            connection, identifier, "Submitted", "Under Review", SUBMITTED, "Company Representative",
        )
        insert_application_event(
            connection, identifier, "Under Review", "Interview", SUBMITTED, "Company Representative",
        )
        insert_application_event(connection, other_id, None, "Submitted", CREATED, "Student")
        transaction.commit()

    with read_transaction(path) as connection:
        own = list_owned_applications(connection, 1)
        assert [row["status"] for row in own] == ["Draft"]
        assert list_owned_applications(connection, 1, internship_id=999) == []
        events = [tuple(event) for event in list_application_events(connection, identifier)]
    assert events == [
        ("Draft", CREATED, "Student"),
        ("Under Review", SUBMITTED, "Company Representative"),
        ("Interview", SUBMITTED, "Company Representative"),
        ("Submitted", LATER, "Student"),
    ]
