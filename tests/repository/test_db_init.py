import sqlite3
from pathlib import Path

import pytest

from app.data import db

STAMP = "2026-01-01T00:00:00.000000Z"
ACCOUNT_SQL = """
    INSERT INTO user_account (id, email, password_hash, role, created_at)
    VALUES (?, ?, ?, ?, ?)
"""
APPLICATION_SQL = """
    INSERT INTO application (id, student_id, internship_id, status,
                             submitted_at, created_at, updated_at)
    VALUES (?, 1, 1, ?, ?, ?, ?)
"""

# Unmarked columns are required TEXT. The other markers describe storage metadata.
SCHEMA = {
    "user_account": "id:pk email password_hash role created_at",
    "student_profile": (
        "student_id:pk full_name:? academic_group:? contact_email:? phone_number:? "
        "skills:array interests:array created_at updated_at"
    ),
    "company": "id:pk representative_id:int name created_at",
    "internship": (
        "id:pk company_id:int status:draft title:? direction:? technology_stack:array description:? "
        "responsibilities:? requirements:? places:int? location:? work_format:? duration:? "
        "mentor_contact:? deadline:? review_revision:zero last_rejected_snapshot:? "
        "last_rejection_comment:? created_at updated_at"
    ),
    "application": (
        "id:pk student_id:int internship_id:int reference:virtual status submitted_at:? "
        "created_at updated_at"
    ),
    "session": "id:pk user_id:int token_hash:blob created_at expires_at revoked_at:?",
    "application_status_history": (
        "id:pk application_id:int previous_status:? new_status changed_at initiator_role"
    ),
    "internship_status_history": (
        "id:pk internship_id:int previous_status:? new_status changed_at initiator_role"
    ),
    "accepted_notification": "id:pk application_id:int created_at read_at:null",
}
COLUMN_METADATA = {
    "": ("TEXT", 1, None, 0, 0),
    "?": ("TEXT", 0, None, 0, 0),
    "pk": ("INTEGER", 1, None, 1, 0),
    "int": ("INTEGER", 1, None, 0, 0),
    "int?": ("INTEGER", 0, None, 0, 0),
    "blob": ("BLOB", 1, None, 0, 0),
    "array": ("TEXT", 1, "'[]'", 0, 0),
    "draft": ("TEXT", 1, "'Draft'", 0, 0),
    "zero": ("INTEGER", 1, "0", 0, 0),
    "virtual": ("TEXT", 1, None, 0, 2),
    "null": ("TEXT", 0, "NULL", 0, 0),
}
FOREIGN_KEYS = {
    "student_profile": {("user_account", "student_id", "id")},
    "company": {("user_account", "representative_id", "id")},
    "internship": {("company", "company_id", "id")},
    "application": {
        ("student_profile", "student_id", "student_id"),
        ("internship", "internship_id", "id"),
    },
    "session": {("user_account", "user_id", "id")},
    "application_status_history": {("application", "application_id", "id")},
    "internship_status_history": {("internship", "internship_id", "id")},
    "accepted_notification": {("application", "application_id", "id")},
}


@pytest.fixture
def db_path(tmp_path: Path) -> Path:
    path = tmp_path / "foundation.sqlite3"
    db.initialize_db(path)
    return path


def test_initialization_creates_the_normative_schema(db_path: Path) -> None:
    with db.connect(db_path) as connection:
        tables = {
            row["name"] for row in connection.execute(
                "SELECT name FROM sqlite_schema WHERE type = 'table' AND name <> 'sqlite_sequence'"
            )
        }
        assert tables == SCHEMA.keys()
        for table, columns in SCHEMA.items():
            expected = []
            for column in columns.split():
                name, _, kind = column.partition(":")
                expected.append((name, *COLUMN_METADATA[kind]))
            actual = connection.execute(
                'SELECT name, type, "notnull", dflt_value, pk, hidden FROM pragma_table_xinfo(?)',
                (table,),
            )
            assert [tuple(row) for row in actual] == expected, table
            foreign_keys = connection.execute(
                'SELECT "table", "from", "to", on_update, on_delete FROM pragma_foreign_key_list(?)',
                (table,),
            )
            assert {tuple(row) for row in foreign_keys} == {
                (*key, "RESTRICT", "RESTRICT") for key in FOREIGN_KEYS.get(table, ())
            }, table


def test_reinitialization_preserves_data(db_path: Path) -> None:
    with db.connect(db_path) as connection:
        connection.execute(ACCOUNT_SQL, (1, "student@example.org", "$argon2id$fixture", "Student", STAMP))
        connection.execute(
            "INSERT INTO student_profile(student_id, created_at, updated_at) VALUES (?, ?, ?)",
            (1, STAMP, STAMP),
        )
    db.initialize_db(db_path)
    with db.connect(db_path) as connection:
        assert connection.execute("SELECT email FROM user_account").fetchone()[0] == "student@example.org"
        row = connection.execute("SELECT student_id, skills, interests FROM student_profile").fetchone()
        assert tuple(row) == (1, "[]", "[]")


def test_connection_settings_and_fk_enforcement(db_path: Path) -> None:
    with db.connect(db_path) as first, db.connect(db_path) as second:
        assert first is not second
        for connection in (first, second):
            assert connection.execute("PRAGMA foreign_keys").fetchone()[0] == 1
            assert connection.execute("PRAGMA journal_mode").fetchone()[0] == "delete"
            assert connection.execute("PRAGMA busy_timeout").fetchone()[0] == 100
            assert not connection.in_transaction
            with pytest.raises(sqlite3.IntegrityError) as error:
                connection.execute(
                    "INSERT INTO company(representative_id, name, created_at) VALUES (?, ?, ?)",
                    (999, "Synthetic company", STAMP),
                )
            assert error.value.sqlite_errorcode == sqlite3.SQLITE_CONSTRAINT_FOREIGNKEY
    for connection in (first, second):
        with pytest.raises(sqlite3.ProgrammingError):
            connection.execute("SELECT 1")


def test_application_reference_and_partial_unique_index(db_path: Path) -> None:
    with db.connect(db_path) as connection:
        connection.executemany(ACCOUNT_SQL, [
            (1, "student@example.org", "$argon2id$fixture", "Student", STAMP),
            (2, "rep@example.org", "$argon2id$fixture", "Company Representative", STAMP),
        ])
        connection.execute(
            "INSERT INTO student_profile(student_id, created_at, updated_at) VALUES (1, ?, ?)",
            (STAMP, STAMP),
        )
        connection.execute(
            "INSERT INTO company(id, representative_id, name, created_at) VALUES (1, 2, ?, ?)",
            ("Synthetic company", STAMP),
        )
        connection.execute(
            "INSERT INTO internship(id, company_id, created_at, updated_at) VALUES (1, 1, ?, ?)",
            (STAMP, STAMP),
        )
        assert connection.execute(
            "SELECT status, technology_stack, review_revision FROM internship"
        ).fetchone()[:] == ("Draft", "[]", 0)
        connection.executemany(APPLICATION_SQL, [
            (1, "Draft", None, STAMP, STAMP),
            (999_999, "Rejected", STAMP, STAMP, STAMP),
            (1_000_000, "Withdrawn", STAMP, STAMP, STAMP),
        ])
        references = connection.execute("SELECT reference FROM application ORDER BY id")
        assert [row[0] for row in references] == ["APP-000001", "APP-999999", "APP-1000000"]
        for status in ("Draft", "Submitted", "Under Review", "Interview", "Accepted"):
            submitted_at = None if status == "Draft" else STAMP
            with pytest.raises(sqlite3.IntegrityError) as error:
                connection.execute(APPLICATION_SQL, (2, status, submitted_at, STAMP, STAMP))
            assert error.value.sqlite_errorcode == sqlite3.SQLITE_CONSTRAINT_UNIQUE


def test_initialization_rolls_back_after_ddl_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = tmp_path / "rollback.sqlite3"
    with monkeypatch.context() as patch:
        patch.setattr(db, "_SCHEMA", db._SCHEMA + "\nCREATE INDEX broken ON missing_table(id);")
        with pytest.raises(sqlite3.OperationalError, match="missing_table"):
            db.initialize_db(path)

    with db.connect(path) as connection:
        assert connection.execute("SELECT name FROM sqlite_schema").fetchall() == []
    db.initialize_db(path)
    with db.connect(path) as connection:
        assert connection.execute("SELECT count(*) FROM user_account").fetchone()[0] == 0
