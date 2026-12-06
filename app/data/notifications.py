"""Accepted notification persistence in the caller's transaction."""

from sqlite3 import Connection


def insert_accepted_notification(
    connection: Connection, application_id: int, timestamp: str,
) -> None:
    connection.execute(
        """INSERT INTO accepted_notification (application_id, created_at, read_at)
           VALUES (?, ?, NULL)""",
        (application_id, timestamp),
    )
