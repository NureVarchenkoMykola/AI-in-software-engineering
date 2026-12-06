"""Application lookups used by shared eligibility checks."""

from sqlite3 import Connection, Row


def find_blocking_application_status(
    connection: Connection, student_id: int, internship_id: int
) -> str | None:
    """Return the blocking state for one student and internship pair."""
    row = connection.execute(
        """SELECT status FROM application
           WHERE student_id = ? AND internship_id = ?
             AND status IN ('Draft', 'Submitted', 'Under Review', 'Interview', 'Accepted')""",
        (student_id, internship_id),
    ).fetchone()
    return row["status"] if row is not None else None


def insert_application(
    connection: Connection, student_id: int, internship_id: int, status: str, timestamp: str
) -> Row:
    return connection.execute(
        """INSERT INTO application
           (student_id, internship_id, status, submitted_at, created_at, updated_at)
           VALUES (?, ?, ?, ?, ?, ?) RETURNING id, reference, status, submitted_at""",
        (student_id, internship_id, status, timestamp if status == "Submitted" else None,
         timestamp, timestamp),
    ).fetchone()
