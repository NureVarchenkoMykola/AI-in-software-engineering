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


def find_credentials(connection: sqlite3.Connection, email: str) -> sqlite3.Row | None:
    return connection.execute(
        "SELECT id, role, password_hash FROM user_account WHERE email = ?", (email,)
    ).fetchone()


def find_session(connection: sqlite3.Connection, digest: bytes) -> sqlite3.Row | None:
    return connection.execute(
        """
        SELECT session.id, session.user_id, session.created_at, session.expires_at,
               session.revoked_at, user_account.role
        FROM session JOIN user_account ON user_account.id = session.user_id
        WHERE session.token_hash = ?
        """,
        (digest,),
    ).fetchone()


def revoke_session(connection: sqlite3.Connection, session_id: int, timestamp: str) -> bool:
    return connection.execute(
        "UPDATE session SET revoked_at = ? WHERE id = ? AND revoked_at IS NULL",
        (timestamp, session_id),
    ).rowcount == 1


def administrator_exists(connection: sqlite3.Connection) -> bool:
    return connection.execute(
        "SELECT 1 FROM user_account WHERE role = 'System Administrator' LIMIT 1"
    ).fetchone() is not None


def purge_old_sessions(connection: sqlite3.Connection, cutoff: str) -> int:
    return connection.execute(
        """
        DELETE FROM session WHERE id IN (
            SELECT id FROM session WHERE expires_at < ? OR revoked_at < ?
            ORDER BY id LIMIT 100
        )
        """,
        (cutoff, cutoff),
    ).rowcount


def revoke_active_sessions(connection: sqlite3.Connection, timestamp: str) -> int:
    return connection.execute(
        "UPDATE session SET revoked_at = ? WHERE revoked_at IS NULL AND expires_at > ?",
        (timestamp, timestamp),
    ).rowcount


def revoke_restored_sessions(connection: sqlite3.Connection, timestamp: str) -> None:
    connection.execute(
        "UPDATE session SET revoked_at = ? WHERE revoked_at IS NULL",
        (timestamp,),
    )
