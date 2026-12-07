import sqlite3
from datetime import UTC, datetime

import pytest
from fastapi.testclient import TestClient

from app.clock import Clock, format_utc
from app.config import AppConfig
from app.data.backup import create_backup, restore_isolated
from app.data.uow import read_transaction, write_transaction
from app.main import create_app

NOW = datetime(2026, 12, 4, tzinfo=UTC)
PROFILE = "/api/v1/students/me/profile"


def _snapshot(path):
    with read_transaction(path) as connection:
        assert connection.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
        assert connection.execute("PRAGMA foreign_key_check").fetchall() == []
        return (
            [tuple(row) for row in connection.execute("SELECT id, email, role FROM user_account ORDER BY id")],
            [tuple(row) for row in connection.execute("SELECT * FROM student_profile ORDER BY student_id")],
            [tuple(row) for row in connection.execute("SELECT * FROM application ORDER BY id")],
            [tuple(row) for row in connection.execute("SELECT * FROM application_status_history ORDER BY id")],
            [tuple(row) for row in connection.execute("SELECT * FROM accepted_notification ORDER BY id")],
            [row[0] for row in connection.execute("SELECT revoked_at FROM session ORDER BY id")],
        )


@pytest.fixture
def source(tmp_path, monkeypatch):
    monkeypatch.setattr("app.services.auth.monotonic", lambda: 10.0)
    path = tmp_path / "source.sqlite"
    with TestClient(create_app(AppConfig(path), clock=Clock(lambda: NOW))) as client:
        result = client.post("/api/v1/auth/signup", json={
            "email": "restore-student@example.org", "password": "Synthetic Restore Password",
            "role": "Student",
        })
        assert result.status_code == 201
        token = {"Authorization": f"Bearer {result.json()['token']}"}
        company = client.post("/api/v1/auth/signup", json={
            "email": "restore-company@example.org", "password": "Synthetic Restore Password",
            "role": "Company Representative", "company_name": "Synthetic Restore Company",
        })
        assert company.status_code == 201
        company_token = {"Authorization": f"Bearer {company.json()['token']}"}
        with write_transaction(path) as transaction:
            timestamp = format_utc(NOW)
            transaction.connection.execute(
                """INSERT INTO internship (id, company_id, status, title, deadline, created_at, updated_at)
                   SELECT 1, id, 'Published', 'Synthetic Restore', '2026-12-04', ?, ? FROM company""",
                (timestamp, timestamp),
            )
            transaction.commit()
        submitted = client.post("/api/v1/internships/1/applications", headers=token,
                                json={"initial_status": "Submitted"})
        assert submitted.status_code == 201
        reference = submitted.json()["application_reference"]
        endpoint = f"/api/v1/companies/me/internships/1/candidates/{reference}/status-commands"
        for expected, target in (("Submitted", "Under Review"), ("Under Review", "Interview"),
                                 ("Interview", "Accepted")):
            assert client.post(endpoint, headers=company_token, json={
                "expected_status": expected, "target_status": target,
            }).status_code == 200
        yield path, token, client


def test_backup_restore_preserves_records_and_invalidates_restored_token(tmp_path, source):
    active, token, active_client = source
    before = _snapshot(active)
    directory = tmp_path / "protected-backups"
    directory.mkdir()
    backup = create_backup(active, directory, NOW)
    assert _snapshot(backup) == before
    restored = restore_isolated(active, backup, tmp_path / "restored.sqlite", NOW)
    state = _snapshot(restored)
    assert state[:-1] == before[:-1]
    assert state[-1] == ["2026-12-04T00:00:00.000000Z"] * 2
    with TestClient(create_app(AppConfig(restored), clock=Clock(lambda: NOW))) as restored_client:
        assert restored_client.get(PROFILE, headers=token).status_code == 401
    assert active_client.get(PROFILE, headers=token).status_code == 200
    assert _snapshot(active) == _snapshot(backup) == before


def test_restore_refuses_active_existing_and_invalid_paths_without_publication(tmp_path, source):
    active, _, _ = source
    before = _snapshot(active)
    backup = create_backup(active, tmp_path, NOW)
    bad = tmp_path / "bad.sqlite"
    bad.write_bytes(b"synthetic invalid SQLite file")
    destination = tmp_path / "unpublished.sqlite"
    for candidate, target in ((active, destination), (backup, active), (backup, backup)):
        with pytest.raises(ValueError):
            restore_isolated(active, candidate, target, NOW)
    with pytest.raises(sqlite3.DatabaseError):
        restore_isolated(active, bad, destination, NOW)
    assert not destination.exists()
    assert not list(tmp_path.glob(".sim-copy-*"))
    assert _snapshot(active) == _snapshot(backup) == before
