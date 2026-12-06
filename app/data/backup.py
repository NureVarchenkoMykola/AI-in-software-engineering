"""Verify and publish isolated SQLite copies without replacing an existing database."""

import os
import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

from app.clock import format_utc
from app.data.accounts import revoke_restored_sessions

_REQUIRED_TABLES = frozenset({
    "user_account", "student_profile", "company", "internship", "application", "session",
    "application_status_history", "internship_status_history", "accepted_notification",
})


def _validate(connection: sqlite3.Connection) -> None:
    check = connection.execute("PRAGMA integrity_check").fetchall()
    if check != [("ok",)] or connection.execute("PRAGMA foreign_key_check").fetchone() is not None:
        raise ValueError("Database integrity verification failed")
    tables = connection.execute("SELECT name FROM sqlite_schema WHERE type = 'table'")
    if not _REQUIRED_TABLES.issubset(name for (name,) in tables):
        raise ValueError("Database is missing required tables")


def _copy_verified(source: Path, destination: Path, *, revoke_at: str | None = None) -> Path:
    source = source.resolve(strict=True)
    if not source.is_file() or destination.exists() or destination.is_symlink():
        raise ValueError("Copy requires an existing source and a new destination")
    parent = destination.parent.resolve(strict=True)
    destination = parent / destination.name
    with TemporaryDirectory(prefix=".sim-copy-", dir=parent) as staging:
        staged = Path(staging) / "database.sqlite"
        with (
            closing(sqlite3.connect(f"{source.as_uri()}?mode=ro", uri=True, timeout=0.1)) as original,
            closing(sqlite3.connect(staged, autocommit=True)) as copy,
        ):
            copy.execute("PRAGMA foreign_keys = ON")
            original.backup(copy, pages=128, progress=_require_backup_progress, sleep=0)
            _validate(copy)
            if revoke_at is not None:
                revoke_restored_sessions(copy, revoke_at)
                _validate(copy)
        # Publish atomically on the same volume without replacing any pre-existing file.
        os.link(staged, destination)
    return destination


def _require_backup_progress(status: int, _remaining: int, _total: int) -> None:
    if status not in (sqlite3.SQLITE_OK, sqlite3.SQLITE_DONE):
        raise sqlite3.OperationalError("Database copy could not acquire a consistent snapshot")


def create_backup(source: Path, directory: Path, now: datetime) -> Path:
    directory = directory.resolve(strict=True)
    name = f"sim-backup-{now:%Y%m%dT%H%M%SZ}-{uuid4().hex}.sqlite"
    return _copy_verified(source, directory / name)


def restore_isolated(active: Path, backup: Path, destination: Path, now: datetime) -> Path:
    """Prepare a separate offline restore with all restored sessions revoked."""
    active = active.resolve(strict=True)
    if backup.resolve(strict=True).samefile(active) or destination.resolve() == active:
        raise ValueError("Restore must not use the active database as backup or destination")
    return _copy_verified(backup, destination, revoke_at=format_utc(now))
