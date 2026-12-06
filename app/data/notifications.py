"""Accepted notification persistence in the caller's transaction."""

from sqlite3 import Connection, Row


def insert_accepted_notification(
    connection: Connection, application_id: int, timestamp: str,
) -> None:
    connection.execute(
        """INSERT INTO accepted_notification (application_id, created_at, read_at)
           VALUES (?, ?, NULL)""",
        (application_id, timestamp),
    )


def latest_owned_unread(connection: Connection, student_id: int) -> Row | None:
    return connection.execute(
        """SELECT n.id AS notification_id, a.reference AS application_reference,
                  i.title AS internship_title, count(*) OVER () AS unread_count
           FROM accepted_notification AS n
           JOIN application AS a ON a.id = n.application_id
           JOIN internship AS i ON i.id = a.internship_id
           WHERE a.student_id = ? AND n.read_at IS NULL
           ORDER BY n.created_at DESC, n.id DESC
           LIMIT 1""",
        (student_id,),
    ).fetchone()


def find_owned_notification(
    connection: Connection, student_id: int, notification_id: int,
) -> Row | None:
    return connection.execute(
        """SELECT n.read_at
           FROM accepted_notification AS n
           JOIN application AS a ON a.id = n.application_id
           WHERE a.student_id = ? AND n.id = ?""",
        (student_id, notification_id),
    ).fetchone()


def mark_notification_read(
    connection: Connection, student_id: int, notification_id: int, timestamp: str,
) -> bool:
    return connection.execute(
        """UPDATE accepted_notification SET read_at = ?
           WHERE id = ? AND read_at IS NULL AND application_id IN (
               SELECT id FROM application WHERE student_id = ?
           )""",
        (timestamp, notification_id, student_id),
    ).rowcount == 1
