"""Application lookups used by shared eligibility checks."""

from sqlite3 import Connection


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
