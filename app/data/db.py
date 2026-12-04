"""SQLite connections and the initial Student Internship Manager schema."""

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

# STRICT enforces storage types; calendar and cross-entity rules belong to the service.
_SCHEMA = """\
BEGIN IMMEDIATE;

CREATE TABLE IF NOT EXISTS user_account (
    id INTEGER PRIMARY KEY NOT NULL CHECK (id > 0),
    email TEXT NOT NULL UNIQUE CHECK (length(email) BETWEEN 1 AND 254),
    password_hash TEXT NOT NULL CHECK (password_hash GLOB '$argon2id$?*'),
    role TEXT NOT NULL CHECK (
        role IN ('Student', 'Company Representative', 'Moderator', 'System Administrator')
    ),
    created_at TEXT NOT NULL
        CHECK (created_at GLOB
            '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]T[0-9][0-9]:[0-9][0-9]:[0-9][0-9].[0-9][0-9][0-9][0-9][0-9][0-9]Z')
) STRICT;

CREATE TABLE IF NOT EXISTS student_profile (
    student_id INTEGER PRIMARY KEY NOT NULL CHECK (student_id > 0)
        REFERENCES user_account(id) ON UPDATE RESTRICT ON DELETE RESTRICT,
    full_name TEXT CHECK (full_name IS NULL OR length(full_name) BETWEEN 1 AND 150),
    academic_group TEXT CHECK (academic_group IS NULL OR length(academic_group) BETWEEN 1 AND 50),
    contact_email TEXT CHECK (contact_email IS NULL OR length(contact_email) <= 254),
    phone_number TEXT CHECK (phone_number IS NULL OR length(phone_number) <= 32),
    skills TEXT NOT NULL DEFAULT '[]' CHECK (
        CASE WHEN json_valid(skills)
             THEN json_type(skills) = 'array' AND json_array_length(skills) <= 50
             ELSE 0 END
    ),
    interests TEXT NOT NULL DEFAULT '[]' CHECK (
        CASE WHEN json_valid(interests)
             THEN json_type(interests) = 'array' AND json_array_length(interests) <= 50
             ELSE 0 END
    ),
    created_at TEXT NOT NULL
        CHECK (created_at GLOB
            '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]T[0-9][0-9]:[0-9][0-9]:[0-9][0-9].[0-9][0-9][0-9][0-9][0-9][0-9]Z'),
    updated_at TEXT NOT NULL
        CHECK (updated_at GLOB
            '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]T[0-9][0-9]:[0-9][0-9]:[0-9][0-9].[0-9][0-9][0-9][0-9][0-9][0-9]Z')
) STRICT;

CREATE TABLE IF NOT EXISTS company (
    id INTEGER PRIMARY KEY NOT NULL CHECK (id > 0),
    representative_id INTEGER NOT NULL UNIQUE
        REFERENCES user_account(id) ON UPDATE RESTRICT ON DELETE RESTRICT,
    name TEXT NOT NULL CHECK (length(name) BETWEEN 1 AND 200),
    created_at TEXT NOT NULL
        CHECK (created_at GLOB
            '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]T[0-9][0-9]:[0-9][0-9]:[0-9][0-9].[0-9][0-9][0-9][0-9][0-9][0-9]Z')
) STRICT;

CREATE TABLE IF NOT EXISTS internship (
    id INTEGER PRIMARY KEY NOT NULL CHECK (id > 0),
    company_id INTEGER NOT NULL REFERENCES company(id) ON UPDATE RESTRICT ON DELETE RESTRICT,
    status TEXT NOT NULL DEFAULT 'Draft' CHECK (status IN (
            'Draft', 'Pending Review', 'Published', 'Rejected', 'Closed'
        )
    ),
    title TEXT CHECK (title IS NULL OR length(title) BETWEEN 1 AND 150),
    direction TEXT CHECK (direction IS NULL OR length(direction) BETWEEN 1 AND 150),
    technology_stack TEXT NOT NULL DEFAULT '[]' CHECK (
        CASE WHEN json_valid(technology_stack)
             THEN json_type(technology_stack) = 'array' AND json_array_length(technology_stack) <= 50
             ELSE 0 END
    ),
    description TEXT CHECK (description IS NULL OR length(description) BETWEEN 1 AND 5000),
    responsibilities TEXT CHECK (responsibilities IS NULL OR length(responsibilities) BETWEEN 1 AND 5000),
    requirements TEXT CHECK (requirements IS NULL OR length(requirements) BETWEEN 1 AND 5000),
    places INTEGER CHECK (places IS NULL OR places > 0),
    location TEXT CHECK (location IS NULL OR length(location) BETWEEN 1 AND 200),
    work_format TEXT CHECK (work_format IS NULL OR work_format IN ('Remote', 'Office')),
    duration TEXT CHECK (duration IS NULL OR length(duration) BETWEEN 1 AND 100),
    mentor_contact TEXT CHECK (mentor_contact IS NULL OR length(mentor_contact) BETWEEN 1 AND 200),
    deadline TEXT CHECK (deadline IS NULL OR deadline GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'),
    review_revision INTEGER NOT NULL DEFAULT 0 CHECK (review_revision >= 0),
    last_rejected_snapshot TEXT CHECK (
        CASE WHEN last_rejected_snapshot IS NULL THEN 1
             WHEN json_valid(last_rejected_snapshot)
             THEN json_type(last_rejected_snapshot) = 'object'
             ELSE 0 END
    ),
    last_rejection_comment TEXT CHECK (
        last_rejection_comment IS NULL OR length(last_rejection_comment) <= 500
    ),
    created_at TEXT NOT NULL
        CHECK (created_at GLOB
            '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]T[0-9][0-9]:[0-9][0-9]:[0-9][0-9].[0-9][0-9][0-9][0-9][0-9][0-9]Z'),
    updated_at TEXT NOT NULL
        CHECK (updated_at GLOB
            '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]T[0-9][0-9]:[0-9][0-9]:[0-9][0-9].[0-9][0-9][0-9][0-9][0-9][0-9]Z')
) STRICT;

CREATE TABLE IF NOT EXISTS application (
    id INTEGER PRIMARY KEY NOT NULL CHECK (id > 0),
    student_id INTEGER NOT NULL REFERENCES student_profile(student_id)
        ON UPDATE RESTRICT ON DELETE RESTRICT,
    internship_id INTEGER NOT NULL REFERENCES internship(id) ON UPDATE RESTRICT ON DELETE RESTRICT,
    reference TEXT GENERATED ALWAYS AS (printf('APP-%06d', id)) VIRTUAL NOT NULL UNIQUE,
    status TEXT NOT NULL CHECK (status IN (
            'Draft', 'Submitted', 'Under Review', 'Interview', 'Accepted', 'Rejected', 'Withdrawn'
        )
    ),
    submitted_at TEXT
        CHECK (submitted_at IS NULL OR submitted_at GLOB
            '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]T[0-9][0-9]:[0-9][0-9]:[0-9][0-9].[0-9][0-9][0-9][0-9][0-9][0-9]Z'),
    created_at TEXT NOT NULL
        CHECK (created_at GLOB
            '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]T[0-9][0-9]:[0-9][0-9]:[0-9][0-9].[0-9][0-9][0-9][0-9][0-9][0-9]Z'),
    updated_at TEXT NOT NULL
        CHECK (updated_at GLOB
            '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]T[0-9][0-9]:[0-9][0-9]:[0-9][0-9].[0-9][0-9][0-9][0-9][0-9][0-9]Z'),
    CHECK ((status = 'Draft') = (submitted_at IS NULL))
) STRICT;

CREATE TABLE IF NOT EXISTS session (
    id INTEGER PRIMARY KEY NOT NULL CHECK (id > 0),
    user_id INTEGER NOT NULL REFERENCES user_account(id) ON UPDATE RESTRICT ON DELETE RESTRICT,
    token_hash BLOB NOT NULL UNIQUE CHECK (length(token_hash) = 32),
    created_at TEXT NOT NULL
        CHECK (created_at GLOB
            '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]T[0-9][0-9]:[0-9][0-9]:[0-9][0-9].[0-9][0-9][0-9][0-9][0-9][0-9]Z'),
    expires_at TEXT NOT NULL
        CHECK (expires_at GLOB
            '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]T[0-9][0-9]:[0-9][0-9]:[0-9][0-9].[0-9][0-9][0-9][0-9][0-9][0-9]Z'),
    revoked_at TEXT
        CHECK (revoked_at IS NULL OR revoked_at GLOB
            '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]T[0-9][0-9]:[0-9][0-9]:[0-9][0-9].[0-9][0-9][0-9][0-9][0-9][0-9]Z')
) STRICT;

CREATE TABLE IF NOT EXISTS application_status_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL CHECK (id > 0),
    application_id INTEGER NOT NULL REFERENCES application(id) ON UPDATE RESTRICT ON DELETE RESTRICT,
    previous_status TEXT CHECK (previous_status IS NULL OR previous_status IN (
            'Draft', 'Submitted', 'Under Review', 'Interview', 'Accepted', 'Rejected', 'Withdrawn'
        )
    ),
    new_status TEXT NOT NULL CHECK (new_status IN (
            'Draft', 'Submitted', 'Under Review', 'Interview', 'Accepted', 'Rejected', 'Withdrawn'
        )
    ),
    changed_at TEXT NOT NULL
        CHECK (changed_at GLOB
            '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]T[0-9][0-9]:[0-9][0-9]:[0-9][0-9].[0-9][0-9][0-9][0-9][0-9][0-9]Z'),
    initiator_role TEXT NOT NULL CHECK (initiator_role IN ('Student', 'Company Representative')),
    CHECK (
        (previous_status IS NULL AND new_status IN ('Draft', 'Submitted'))
        OR (previous_status IS NOT NULL AND previous_status <> new_status)
    )
) STRICT;

CREATE TABLE IF NOT EXISTS internship_status_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL CHECK (id > 0),
    internship_id INTEGER NOT NULL REFERENCES internship(id) ON UPDATE RESTRICT ON DELETE RESTRICT,
    previous_status TEXT CHECK (previous_status IS NULL OR previous_status IN (
            'Draft', 'Pending Review', 'Published', 'Rejected', 'Closed'
        )
    ),
    new_status TEXT NOT NULL CHECK (new_status IN (
            'Draft', 'Pending Review', 'Published', 'Rejected', 'Closed'
        )
    ),
    changed_at TEXT NOT NULL
        CHECK (changed_at GLOB
            '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]T[0-9][0-9]:[0-9][0-9]:[0-9][0-9].[0-9][0-9][0-9][0-9][0-9][0-9]Z'),
    initiator_role TEXT NOT NULL CHECK (initiator_role IN ('Company Representative', 'Moderator')),
    CHECK (
        (previous_status IS NULL AND new_status = 'Draft')
        OR (previous_status IS NOT NULL AND previous_status <> new_status)
    )
) STRICT;

CREATE TABLE IF NOT EXISTS accepted_notification (
    id INTEGER PRIMARY KEY NOT NULL CHECK (id > 0),
    application_id INTEGER NOT NULL UNIQUE
        REFERENCES application(id) ON UPDATE RESTRICT ON DELETE RESTRICT,
    created_at TEXT NOT NULL
        CHECK (created_at GLOB
            '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]T[0-9][0-9]:[0-9][0-9]:[0-9][0-9].[0-9][0-9][0-9][0-9][0-9][0-9]Z'),
    read_at TEXT
        CHECK (read_at IS NULL OR read_at GLOB
            '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]T[0-9][0-9]:[0-9][0-9]:[0-9][0-9].[0-9][0-9][0-9][0-9][0-9][0-9]Z') DEFAULT NULL
) STRICT;

CREATE INDEX IF NOT EXISTS ix_session_user ON session(user_id);
CREATE INDEX IF NOT EXISTS ix_session_expiry ON session(expires_at);
CREATE INDEX IF NOT EXISTS ix_internship_company_status ON internship(company_id, status, id);
CREATE INDEX IF NOT EXISTS ix_internship_status_deadline ON internship(status, deadline, id);
CREATE INDEX IF NOT EXISTS ix_application_student ON application(student_id, status, internship_id);
CREATE INDEX IF NOT EXISTS ix_application_internship ON application(internship_id, status, student_id);
CREATE UNIQUE INDEX IF NOT EXISTS ux_application_blocking_pair
    ON application(student_id, internship_id)
    WHERE status IN ('Draft', 'Submitted', 'Under Review', 'Interview', 'Accepted');
CREATE INDEX IF NOT EXISTS ix_application_history_order
    ON application_status_history(application_id, changed_at, id);
CREATE INDEX IF NOT EXISTS ix_internship_history_order
    ON internship_status_history(internship_id, changed_at, id);
"""


@contextmanager
def connect(db_path: Path) -> Iterator[sqlite3.Connection]:
    """Open and close one configured connection on the calling thread."""
    if sqlite3.sqlite_version_info < (3, 38, 0):
        raise RuntimeError("SQLite 3.38 or later is required")

    connection = sqlite3.connect(
        db_path,
        timeout=0.1,
        autocommit=sqlite3.LEGACY_TRANSACTION_CONTROL,
        isolation_level=None,
    )
    try:
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        if connection.execute("PRAGMA foreign_keys").fetchone()[0] != 1:
            raise RuntimeError("SQLite foreign key enforcement is unavailable")
        if connection.execute("PRAGMA journal_mode = DELETE").fetchone()[0] != "delete":
            raise RuntimeError("SQLite DELETE journal mode is unavailable")
        connection.execute("PRAGMA synchronous = FULL")
        yield connection
    finally:
        connection.close()


def initialize_db(db_path: Path) -> None:
    """Create missing schema objects atomically in the configured database."""
    with connect(db_path) as connection:
        try:
            # executescript starts on a fresh connection with no pending transaction.
            connection.executescript(_SCHEMA)
            connection.execute("COMMIT")
        except sqlite3.Error:
            if connection.in_transaction:
                connection.execute("ROLLBACK")
            raise
