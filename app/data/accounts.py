"""Account, company, profile, and session writes within a caller-owned transaction."""

import sqlite3


def email_exists(connection: sqlite3.Connection, email: str) -> bool:
    return connection.execute(
        "SELECT 1 FROM user_account WHERE email = ?", (email,)
    ).fetchone() is not None


def insert_account(
    connection: sqlite3.Connection, email: str, password_hash: str, role: str, created_at: str
) -> int:
    row = connection.execute(
        """
        INSERT INTO user_account(email, password_hash, role, created_at)
        VALUES (?, ?, ?, ?) RETURNING id
        """,
        (email, password_hash, role, created_at),
    ).fetchone()
    return row["id"]


def insert_profile(connection: sqlite3.Connection, account_id: int, created_at: str) -> None:
    connection.execute(
        "INSERT INTO student_profile(student_id, created_at, updated_at) VALUES (?, ?, ?)",
        (account_id, created_at, created_at),
    )


def insert_company(
    connection: sqlite3.Connection, account_id: int, name: str, created_at: str
) -> None:
    connection.execute(
        "INSERT INTO company(representative_id, name, created_at) VALUES (?, ?, ?)",
        (account_id, name, created_at),
    )


def insert_session(
    connection: sqlite3.Connection, account_id: int, digest: bytes, created_at: str, expires_at: str
) -> None:
    connection.execute(
        "INSERT INTO session(user_id, token_hash, created_at, expires_at) VALUES (?, ?, ?, ?)",
        (account_id, digest, created_at, expires_at),
    )
