import sqlite3

import pytest
from test_application_tx import CREATED, LATER, SUBMITTED
from test_application_tx import application_db as application_db

from app.data.notifications import (
    find_owned_notification,
    insert_accepted_notification,
    latest_owned_unread,
    mark_notification_read,
)
from app.data.uow import read_transaction, write_transaction


def test_notification_persistence_scoped_read_and_one_time_update(application_db):
    path, _, _ = application_db
    with write_transaction(path) as transaction:
        connection = transaction.connection
        application_id = connection.execute(
            "UPDATE application SET status = 'Accepted' WHERE student_id = ? RETURNING id", (2,),
        ).fetchone()["id"]
        connection.execute("UPDATE internship SET title = ?", ("Synthetic Internship",))
        insert_accepted_notification(connection, application_id, CREATED)
        transaction.commit()
    with read_transaction(path) as connection:
        latest = latest_owned_unread(connection, 2)
        identifier = latest["notification_id"]
        assert latest["unread_count"] == 1
        assert latest["internship_title"] == "Synthetic Internship"
        assert latest_owned_unread(connection, 1) is None
        assert find_owned_notification(connection, 1, identifier) is None
        assert find_owned_notification(connection, 2, identifier)["read_at"] is None
    with write_transaction(path) as transaction:
        connection = transaction.connection
        assert not mark_notification_read(connection, 1, identifier, LATER)
        assert mark_notification_read(connection, 2, identifier, SUBMITTED)
        assert not mark_notification_read(connection, 2, identifier, LATER)
        transaction.commit()
    with pytest.raises(sqlite3.IntegrityError), write_transaction(path) as transaction:
        insert_accepted_notification(transaction.connection, application_id, LATER)
    with read_transaction(path) as connection:
        assert latest_owned_unread(connection, 2) is None
        assert find_owned_notification(connection, 2, identifier)["read_at"] == SUBMITTED
        assert connection.execute("SELECT COUNT(*) FROM accepted_notification").fetchone()[0] == 1
