"""Status history stored in the caller's transaction."""

from sqlite3 import Connection, Row


def insert_initial_internship_event(
    connection: Connection, internship_id: int, timestamp: str
) -> None:
    insert_internship_event(
        connection, internship_id, None, "Draft", timestamp, "Company Representative"
    )


def insert_internship_event(
    connection: Connection, internship_id: int, previous: str | None, target: str,
    timestamp: str, role: str,
) -> None:
    connection.execute(
        """INSERT INTO internship_status_history
           (internship_id, previous_status, new_status, changed_at, initiator_role)
           VALUES (?, ?, ?, ?, ?)""",
        (internship_id, previous, target, timestamp, role),
    )


def review_cycle_count(connection: Connection, internship_id: int) -> int:
    return connection.execute(
        """SELECT count(*) FROM internship_status_history
           WHERE internship_id = ? AND new_status = 'Pending Review'""",
        (internship_id,),
    ).fetchone()[0]


def insert_application_event(
    connection: Connection, application_id: int, previous: str | None,
    target: str, timestamp: str, role: str,
) -> None:
    connection.execute(
        """INSERT INTO application_status_history
           (application_id, previous_status, new_status, changed_at, initiator_role)
           VALUES (?, ?, ?, ?, ?)""",
        (application_id, previous, target, timestamp, role),
    )


def list_application_events(connection: Connection, application_id: int) -> list[Row]:
    return connection.execute(
        """SELECT new_status, changed_at, initiator_role
           FROM application_status_history WHERE application_id = ?
           ORDER BY changed_at, id""",
        (application_id,),
    ).fetchall()
