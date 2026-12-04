from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from app import cli
from app.clock import Clock, format_utc
from app.data import accounts
from app.data.db import initialize_db
from app.data.uow import read_transaction, write_transaction
from app.services.auth import BootstrapUnavailable, SignupService

PASSWORD = "Synthetic Staff Password"
ADMIN = "admin@example.org"


def interactive(monkeypatch, emails: list[str], passwords: list[str]) -> None:
    email_values = iter(emails)
    password_values = iter(passwords)
    monkeypatch.setattr("builtins.input", lambda _: next(email_values))
    monkeypatch.setattr(cli.getpass, "getpass", lambda _: next(password_values))


def test_cli_bootstrap_and_staff_provisioning(tmp_path: Path, monkeypatch, capsys) -> None:
    path = tmp_path / "staff.sqlite3"
    monkeypatch.setenv("SIM_DB_PATH", str(path))
    interactive(monkeypatch, [" ADMIN@EXAMPLE.ORG "], [PASSWORD])
    assert cli.main(["bootstrap-admin", "--maintenance"]) == 0
    interactive(monkeypatch, ["another@example.org"], [PASSWORD])
    assert cli.main(["bootstrap-admin", "--maintenance"]) == 1
    interactive(monkeypatch, [ADMIN, "moderator@example.org"], ["wrong", PASSWORD])
    assert cli.main(["create-staff", "--role", "Moderator"]) == 1
    interactive(monkeypatch, [ADMIN, " MODERATOR@EXAMPLE.ORG "], [PASSWORD, PASSWORD])
    assert cli.main(["create-staff", "--role", "Moderator"]) == 0
    interactive(monkeypatch, [ADMIN, "second-admin@example.org"], [PASSWORD, PASSWORD])
    assert cli.main(["create-staff", "--role", "System Administrator"]) == 0
    interactive(monkeypatch, ["moderator@example.org", "denied@example.org"], [PASSWORD, PASSWORD])
    assert cli.main(["create-staff", "--role", "Moderator"]) == 1
    interactive(monkeypatch, [ADMIN, " MODERATOR@example.org "], [PASSWORD, PASSWORD])
    assert cli.main(["create-staff", "--role", "Moderator"]) == 1
    with pytest.raises(SystemExit) as invalid_role:
        cli.main(["create-staff", "--role", "Student"])
    assert invalid_role.value.code == 2
    captured = capsys.readouterr()
    assert PASSWORD not in captured.out + captured.err
    assert ADMIN not in captured.out + captured.err
    with read_transaction(path) as connection:
        assert [tuple(row) for row in connection.execute(
            "SELECT email, role FROM user_account ORDER BY id"
        )] == [
            (ADMIN, "System Administrator"),
            ("moderator@example.org", "Moderator"),
            ("second-admin@example.org", "System Administrator"),
        ]
        assert connection.execute("SELECT count(*) FROM session").fetchone()[0] == 0
        assert {row[0].split("$")[1] for row in connection.execute(
            "SELECT password_hash FROM user_account"
        )} == {"argon2id"}


def test_concurrent_bootstrap_creates_one_first_admin(tmp_path: Path) -> None:
    path = tmp_path / "bootstrap.sqlite3"
    initialize_db(path)

    def bootstrap(email: str) -> str:
        try:
            SignupService(path, Clock()).bootstrap(email, PASSWORD)
        except BootstrapUnavailable:
            return "already bootstrapped"
        return "created"

    with ThreadPoolExecutor(max_workers=2) as pool:
        outcomes = list(pool.map(bootstrap, [ADMIN, "other@example.org"]))
    assert sorted(outcomes) == ["already bootstrapped", "created"]
    with read_transaction(path) as connection:
        assert connection.execute("SELECT count(*) FROM user_account").fetchone()[0] == 1


def test_session_maintenance_removes_only_eligible_sessions(tmp_path: Path) -> None:
    path = tmp_path / "retention.sqlite3"
    now = datetime(2026, 12, 4, tzinfo=UTC)
    initialize_db(path)
    service = SignupService(path, Clock(lambda: now))
    service.bootstrap(ADMIN, PASSWORD)
    with write_transaction(path) as transaction:
        connection = transaction.connection
        user = accounts.insert_account(
            connection, "student@example.org", "$argon2id$synthetic", "Student", format_utc(now)
        )
        for marker, days in ((1, -8), (2, -7), (3, 1), (4, 1)):
            accounts.insert_session(
                connection, user, bytes([marker]) * 32,
                format_utc(now + timedelta(days=days - 1)), format_utc(now + timedelta(days=days)),
            )
        connection.execute(
            "UPDATE session SET revoked_at = ? WHERE token_hash = ?",
            (format_utc(now - timedelta(days=8)), bytes([4]) * 32),
        )
        transaction.commit()
    assert service.purge_sessions(ADMIN, PASSWORD) == 2
    with read_transaction(path) as connection:
        assert [row[0][0] for row in connection.execute(
            "SELECT token_hash FROM session ORDER BY id"
        )] == [2, 3]
    assert service.revoke_sessions_after_clock_recovery(ADMIN, PASSWORD) == 1
    with read_transaction(path) as connection:
        assert [row[0][0] for row in connection.execute(
            "SELECT token_hash FROM session WHERE revoked_at IS NOT NULL"
        )] == [3]
