from datetime import UTC, datetime, timedelta

import pytest

from app import cli
from app.clock import Clock, format_utc
from app.data import accounts
from app.data.db import initialize_db
from app.data.uow import read_transaction, write_transaction
from app.services.auth import ClockUnsafe, SignupService

ADMIN = "maintenance-admin@example.org"
PASSWORD = "Synthetic Maintenance Password"
NOW = datetime(2026, 12, 4, tzinfo=UTC)


@pytest.fixture
def maintenance(tmp_path, monkeypatch):
    active = tmp_path / "active.sqlite"
    initialize_db(active)
    wall = [NOW]
    monkeypatch.setattr("app.services.auth.monotonic", lambda: 10.0)
    service = SignupService(active, Clock(lambda: wall[0]))
    service.bootstrap(ADMIN, PASSWORD)
    monkeypatch.setenv("SIM_DB_PATH", str(active))
    monkeypatch.setattr("builtins.input", lambda _: ADMIN)
    monkeypatch.setattr(cli, "_secret", lambda _: PASSWORD)
    monkeypatch.setattr(cli, "Clock", lambda: Clock(lambda: wall[0]))
    return active, service, wall


def test_backup_restore_cli_requires_authorization_and_offline_confirmation(tmp_path, maintenance, monkeypatch, capsys):
    directory = tmp_path / "protected"
    directory.mkdir()
    assert cli.main(["backup", "--directory", str(directory)]) == 0
    backup, = directory.glob("sim-backup-*.sqlite")
    destination = tmp_path / "isolated.sqlite"
    args = ["restore-test", "--backup", str(backup), "--destination", str(destination)]
    with pytest.raises(SystemExit) as missing_flag:
        cli.main(args)
    assert missing_flag.value.code == 2 and not destination.exists()
    assert cli.main([*args, "--maintenance"]) == 0
    assert destination.is_file()
    assert cli.main([*args, "--maintenance"]) == 1
    monkeypatch.setattr(cli, "_secret", lambda _: "invalid maintenance password")
    assert cli.main(["backup", "--directory", str(directory)]) == 1
    assert list(directory.glob("*.sqlite")) == [backup]
    assert PASSWORD not in capsys.readouterr().err


def test_retention_boundary_repeated_run_and_clock_failure(maintenance):
    active, service, wall = maintenance
    cutoff = NOW - timedelta(days=7)
    with write_transaction(active) as transaction:
        connection = transaction.connection
        student = accounts.insert_account(
            connection, "retention-student@example.org", "$argon2id$synthetic", "Student", format_utc(cutoff),
        )
        for marker, expires, revoked in (
            (1, cutoff - timedelta(microseconds=1), None), (2, cutoff, None),
            (3, NOW + timedelta(hours=1), None),
            (4, cutoff + timedelta(hours=1), cutoff - timedelta(microseconds=1)),
            (5, cutoff + timedelta(hours=1), cutoff),
        ):
            accounts.insert_session(
                connection, student, bytes([marker]) * 32,
                format_utc(expires - timedelta(days=1)), format_utc(expires),
            )
            if revoked is not None:
                connection.execute(
                    "UPDATE session SET revoked_at = ? WHERE token_hash = ?",
                    (format_utc(revoked), bytes([marker]) * 32),
                )
        transaction.commit()
    assert cli.main(["purge-sessions"]) == 0
    assert service.purge_sessions(ADMIN, PASSWORD) == 0
    wall[0] -= timedelta(seconds=2)
    with pytest.raises(ClockUnsafe):
        service.purge_sessions(ADMIN, PASSWORD)
    with read_transaction(active) as connection:
        assert [row[0][0] for row in connection.execute("SELECT token_hash FROM session ORDER BY id")] == [2, 3, 5]
        assert connection.execute("SELECT count(*) FROM user_account").fetchone()[0] == 2
