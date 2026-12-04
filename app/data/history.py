"""Initial internship history in the caller's write transaction."""

from sqlite3 import Connection


def insert_initial_internship_event(
    connection: Connection, internship_id: int, timestamp: str
) -> None:
    connection.execute(
        """INSERT INTO internship_status_history
           (internship_id, previous_status, new_status, changed_at, initiator_role)
           VALUES (?, NULL, 'Draft', ?, 'Company Representative')""",
        (internship_id, timestamp),
    )
