"""Application lookups used by shared eligibility checks."""

from sqlite3 import Connection, Row


def find_blocking_application_status(
    connection: Connection, student_id: int, internship_id: int, *, exclude_id: int | None = None
) -> str | None:
    """Return the blocking state for one student and internship pair."""
    row = connection.execute(
        """SELECT status FROM application
           WHERE student_id = ? AND internship_id = ?
             AND (? IS NULL OR id <> ?)
             AND status IN ('Draft', 'Submitted', 'Under Review', 'Interview', 'Accepted')""",
        (student_id, internship_id, exclude_id, exclude_id),
    ).fetchone()
    return row["status"] if row is not None else None


def find_owned_application(connection: Connection, student_id: int, reference: str) -> Row | None:
    return connection.execute(
        """SELECT a.id, a.internship_id, a.reference, a.status, a.submitted_at,
                  i.title, i.status AS internship_status, i.deadline, c.name AS company_name
           FROM application AS a
           JOIN internship AS i ON i.id = a.internship_id
           JOIN company AS c ON c.id = i.company_id
           WHERE a.student_id = ? AND a.reference = ?""",
        (student_id, reference),
    ).fetchone()


def list_owned_applications(
    connection: Connection, student_id: int, internship_id: int | None = None,
) -> list[Row]:
    """Read the student-scoped list within the caller's snapshot."""
    return connection.execute(
        """SELECT a.reference, a.status, a.internship_id, a.submitted_at,
                  i.title, c.name AS company_name
           FROM application AS a
           JOIN internship AS i ON i.id = a.internship_id
           JOIN company AS c ON c.id = i.company_id
           WHERE a.student_id = ? AND (? IS NULL OR a.internship_id = ?)
           ORDER BY a.id ASC""",
        (student_id, internship_id, internship_id),
    ).fetchall()


def list_candidate_profiles(connection: Connection, internship_id: int) -> list[Row]:
    """Project only the profile and application fields allowed by API-22."""
    return connection.execute(
        """SELECT p.full_name, a.reference AS application_reference, a.status AS application_status,
                  p.skills, p.interests, p.contact_email, p.phone_number
           FROM application AS a
           JOIN student_profile AS p ON p.student_id = a.student_id
           WHERE a.internship_id = ? AND a.status <> 'Draft'
           ORDER BY a.id ASC""",
        (internship_id,),
    ).fetchall()


def submit_draft(
    connection: Connection, student_id: int, application_id: int, timestamp: str
) -> Row | None:
    return connection.execute(
        """UPDATE application SET status = 'Submitted', submitted_at = ?, updated_at = ?
           WHERE id = ? AND student_id = ? AND status = 'Draft' AND submitted_at IS NULL
           RETURNING id, reference, status, submitted_at""",
        (timestamp, timestamp, application_id, student_id),
    ).fetchone()


def withdraw_application(
    connection: Connection, student_id: int, application_id: int,
    expected_status: str, timestamp: str,
) -> Row | None:
    return connection.execute(
        """UPDATE application SET status = 'Withdrawn', updated_at = ?
           WHERE id = ? AND student_id = ? AND status = ?
             AND status IN ('Submitted', 'Under Review', 'Interview')
           RETURNING id, reference, status, submitted_at""",
        (timestamp, application_id, student_id, expected_status),
    ).fetchone()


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
