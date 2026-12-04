"""Short-lived read and write units of work for SQLite."""

import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from app.data.db import connect


class WriteTransaction:
    """Expose the connection to repositories and commit explicitly at the service boundary."""

    def __init__(self, connection: sqlite3.Connection) -> None:
        self.connection = connection
        self._commit_attempted = False

    def commit(self) -> None:
        """Attempt COMMIT once. A failure propagates to the caller."""
        if self._commit_attempted:
            raise RuntimeError("COMMIT was already attempted for this transaction")
        self._commit_attempted = True
        self.connection.execute("COMMIT")


@contextmanager
def read_transaction(db_path: Path) -> Iterator[sqlite3.Connection]:
    """Use one deferred, read-only snapshot for an operation."""
    with _transaction(db_path, write=False) as connection:
        yield connection


@contextmanager
def write_transaction(db_path: Path) -> Iterator[WriteTransaction]:
    """Acquire the writer lock and roll back on exit unless commit completed."""
    with _transaction(db_path, write=True) as connection:
        yield WriteTransaction(connection)


@contextmanager
def _transaction(db_path: Path, *, write: bool) -> Iterator[sqlite3.Connection]:
    primary_error: BaseException | None = None
    try:
        with connect(db_path) as connection:
            try:
                if write:
                    connection.execute("BEGIN IMMEDIATE")
                else:
                    connection.execute("PRAGMA query_only = ON")
                    connection.execute("BEGIN")
                yield connection
            except BaseException as error:
                primary_error = error
                try:
                    _rollback_if_active(connection)
                except sqlite3.Error as rollback_error:
                    error.add_note(f"SQLite rollback failed: {rollback_error}")
                raise
            else:
                _rollback_if_active(connection)
    except BaseException as error:
        if primary_error is not None and error is not primary_error:
            primary_error.add_note(f"SQLite cleanup failed: {error}")
            raise primary_error from None
        raise


def _rollback_if_active(connection: sqlite3.Connection) -> None:
    # An active transaction can still be rolled back. An inactive one after
    # a failed COMMIT gives no assurance about whether the write persisted.
    if connection.in_transaction:
        connection.execute("ROLLBACK")
