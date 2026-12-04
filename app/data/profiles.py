"""Persistence for the six editable fields of a student profile."""

import json
import sqlite3
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class StudentProfile:
    full_name: str | None
    academic_group: str | None
    contact_email: str | None
    phone_number: str | None
    skills: list[str]
    interests: list[str]


def load_profile(connection: sqlite3.Connection, student_id: int) -> StudentProfile:
    row = connection.execute(
        """SELECT full_name, academic_group, contact_email, phone_number, skills, interests
           FROM student_profile WHERE student_id = ?""",
        (student_id,),
    ).fetchone()
    if row is None:
        raise RuntimeError("Student account has no profile")
    return StudentProfile(*row[:4], json.loads(row["skills"]), json.loads(row["interests"]))


def update_profile(
    connection: sqlite3.Connection, student_id: int, profile: StudentProfile, timestamp: str
) -> None:
    connection.execute(
        """UPDATE student_profile
           SET full_name = ?, academic_group = ?, contact_email = ?, phone_number = ?,
               skills = ?, interests = ?, updated_at = ?
           WHERE student_id = ?""",
        (
            profile.full_name, profile.academic_group, profile.contact_email, profile.phone_number,
            json.dumps(profile.skills, ensure_ascii=False),
            json.dumps(profile.interests, ensure_ascii=False),
            timestamp, student_id,
        ),
    )
