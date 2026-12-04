import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

import pytest

from app.data import db, uow


@pytest.fixture
def db_path(tmp_path: Path) -> Path:
    path = tmp_path / "uow.sqlite3"
    with db.connect(path) as connection:
        connection.execute("CREATE TABLE sample (value TEXT NOT NULL)")
    return path


def stored_values(db_path: Path) -> list[str]:
    with db.connect(db_path) as connection:
        return [row[0] for row in connection.execute("SELECT value FROM sample ORDER BY rowid")]


def assert_closed(connection: sqlite3.Connection) -> None:
    with pytest.raises(sqlite3.ProgrammingError, match="closed"):
        connection.execute("SELECT 1")


def test_explicit_commit_persists_data_and_closes_connection(db_path: Path) -> None:
    with uow.write_transaction(db_path) as transaction:
        connection = transaction.connection
        connection.execute("INSERT INTO sample VALUES (?)", ("committed",))
        assert stored_values(db_path) == []
        transaction.commit()
        assert not connection.in_transaction
    assert_closed(connection)
    assert stored_values(db_path) == ["committed"]


def test_body_error_is_preserved_and_all_writes_are_rolled_back(db_path: Path) -> None:
    failure = ValueError("synthetic application failure")
    with pytest.raises(ValueError) as error, uow.write_transaction(db_path) as transaction:
        connection = transaction.connection
        connection.execute("INSERT INTO sample VALUES (?)", ("first",))
        connection.execute("INSERT INTO sample VALUES (?)", ("second",))
        raise failure
    assert error.value is failure
    assert_closed(connection)
    assert stored_values(db_path) == []


def test_normal_exit_without_commit_rolls_back(db_path: Path) -> None:
    with uow.write_transaction(db_path) as transaction:
        connection = transaction.connection
        connection.execute("INSERT INTO sample VALUES (?)", ("uncommitted",))
    assert_closed(connection)
    assert stored_values(db_path) == []


def test_read_transaction_is_deferred_and_read_only(db_path: Path) -> None:
    with db.connect(db_path) as writer:
        writer.execute("INSERT INTO sample VALUES (?)", ("existing",))
        with uow.read_transaction(db_path) as reader:
            assert reader.in_transaction
            # A deferred BEGIN allows another writer to take its reserved lock.
            writer.execute("BEGIN IMMEDIATE")
            try:
                assert reader.execute("SELECT value FROM sample").fetchone()[0] == "existing"
                with pytest.raises(sqlite3.OperationalError) as error:
                    reader.execute("INSERT INTO sample VALUES (?)", ("forbidden",))
                assert error.value.sqlite_errorcode == sqlite3.SQLITE_READONLY
            finally:
                writer.execute("ROLLBACK")
        assert_closed(reader)
    assert stored_values(db_path) == ["existing"]


def test_write_locks_before_body_and_failed_begin_closes_connection(
    db_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    opened: list[sqlite3.Connection] = []

    @contextmanager
    def track_connection(path: Path) -> Iterator[sqlite3.Connection]:
        with db.connect(path) as connection:
            opened.append(connection)
            yield connection

    monkeypatch.setattr(uow, "connect", track_connection)
    with uow.write_transaction(db_path) as transaction:
        assert transaction.connection.in_transaction
        with pytest.raises(sqlite3.OperationalError) as error:
            with uow.write_transaction(db_path):
                pytest.fail("A second writer entered its body while the writer lock was held")
        assert error.value.sqlite_errorcode == sqlite3.SQLITE_BUSY
        assert len(opened) == 2
        assert_closed(opened[1])
    assert_closed(opened[0])


def test_rejected_commit_propagates_and_is_not_retried(db_path: Path) -> None:
    statements: list[str] = []

    def deny_commit(action: int, operation: str | None, *_args: str | None) -> int:
        if action == sqlite3.SQLITE_TRANSACTION and operation is not None:
            statements.append(operation)
            if operation == "COMMIT":
                return sqlite3.SQLITE_DENY
        return sqlite3.SQLITE_OK

    with pytest.raises(sqlite3.DatabaseError) as error, uow.write_transaction(db_path) as tx:
        connection = tx.connection
        connection.execute("INSERT INTO sample VALUES (?)", ("rejected",))
        connection.set_authorizer(deny_commit)
        tx.commit()
    assert error.value.sqlite_errorcode == sqlite3.SQLITE_AUTH
    assert statements == ["COMMIT", "ROLLBACK"]
    assert_closed(connection)
    assert stored_values(db_path) == []


def test_error_reported_after_commit_does_not_trigger_rollback_or_replay(
    db_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    failure = sqlite3.OperationalError("synthetic failure after COMMIT")
    statements: list[str] = []

    class ReportFailureAfterCommit:
        def __init__(self, connection: sqlite3.Connection) -> None:
            self.connection = connection

        @property
        def in_transaction(self) -> bool:
            return self.connection.in_transaction

        def execute(self, sql: str, params: tuple[str, ...] = ()) -> sqlite3.Cursor:
            statements.append(sql)
            cursor = self.connection.execute(sql, params)
            if sql == "COMMIT":
                raise failure
            return cursor

    @contextmanager
    def connect_with_commit_failure(path: Path) -> Iterator[ReportFailureAfterCommit]:
        with db.connect(path) as connection:
            yield ReportFailureAfterCommit(connection)

    monkeypatch.setattr(uow, "connect", connect_with_commit_failure)
    with pytest.raises(sqlite3.OperationalError) as error:
        with uow.write_transaction(db_path) as transaction:
            insert = "INSERT INTO sample VALUES (?)"
            transaction.connection.execute(insert, ("persisted",))
            transaction.commit()
    assert error.value is failure
    assert statements == ["BEGIN IMMEDIATE", insert, "COMMIT"]
    assert stored_values(db_path) == ["persisted"]


def test_rollback_error_does_not_replace_primary_error(db_path: Path) -> None:
    failure = ValueError("synthetic body failure before rollback")

    def deny_rollback(action: int, operation: str | None, *_args: str | None) -> int:
        if action == sqlite3.SQLITE_TRANSACTION and operation == "ROLLBACK":
            return sqlite3.SQLITE_DENY
        return sqlite3.SQLITE_OK

    with pytest.raises(ValueError) as error, uow.write_transaction(db_path) as transaction:
        connection = transaction.connection
        connection.execute("INSERT INTO sample VALUES (?)", ("discarded",))
        connection.set_authorizer(deny_rollback)
        raise failure
    assert error.value is failure
    assert any("SQLite rollback failed" in note for note in error.value.__notes__)
    assert_closed(connection)
    assert stored_values(db_path) == []
