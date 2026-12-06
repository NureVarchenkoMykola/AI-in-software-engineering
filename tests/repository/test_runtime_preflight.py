import sqlite3
from datetime import UTC, datetime
from zoneinfo import ZoneInfo

import pytest
from fastapi.testclient import TestClient

from app.clock import format_utc
from app.config import AppConfig
from app.data import accounts
from app.data.db import initialize_db
from app.data.uow import read_transaction, write_transaction
from app.main import create_app


def test_runtime_sqlite_capabilities_and_rollback(tmp_path):
    path = tmp_path / "preflight.sqlite"
    initialize_db(path)
    assert sqlite3.sqlite_version_info >= (3, 38)
    assert ZoneInfo("Europe/Kyiv").key == "Europe/Kyiv"
    timestamp = format_utc(datetime(2026, 12, 4, tzinfo=UTC))
    with write_transaction(path) as transaction:
        connection = transaction.connection
        assert connection.in_transaction
        assert connection.execute("PRAGMA journal_mode").fetchone()[0] == "delete"
        assert connection.execute("PRAGMA foreign_keys").fetchone()[0] == 1
        assert tuple(connection.execute(
            """SELECT json_valid('[1]'), json_type('[1]'), json_array_length('[1]')"""
        ).fetchone()) == (1, "array", 1)
        student = accounts.insert_account(connection, "preflight-s@example.org", "$argon2id$synthetic", "Student", timestamp)
        company = accounts.insert_account(
            connection, "preflight-c@example.org", "$argon2id$synthetic", "Company Representative", timestamp,
        )
        accounts.insert_profile(connection, student, timestamp)
        accounts.insert_company(connection, company, "Synthetic Company", timestamp)
        connection.execute(
            "INSERT INTO internship (id, company_id, created_at, updated_at) VALUES (1, 1, ?, ?)",
            (timestamp, timestamp),
        )
        statement = """INSERT INTO application (student_id, internship_id, status, created_at, updated_at)
                       VALUES (?, ?, 'Draft', ?, ?) RETURNING reference"""
        assert connection.execute(statement, (student, 1, timestamp, timestamp)).fetchone()[0] == "APP-000001"
        with pytest.raises(sqlite3.IntegrityError, match="UNIQUE"):
            connection.execute(statement, (student, 1, timestamp, timestamp))
        with pytest.raises(sqlite3.IntegrityError, match="FOREIGN KEY"):
            connection.execute(statement, (student, 999, timestamp, timestamp))
        with pytest.raises(sqlite3.OperationalError, match="locked"), write_transaction(path):
            pytest.fail("A second writer acquired BEGIN IMMEDIATE")
    with read_transaction(path) as connection:
        assert connection.execute("SELECT COUNT(*) FROM application").fetchone()[0] == 0
        assert connection.execute("PRAGMA foreign_keys").fetchone()[0] == 1
        assert connection.execute("PRAGMA foreign_key_check").fetchall() == []


def test_core_health_and_file_isolation_without_llm(tmp_path, monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("SIM_DB_PATH", raising=False)
    first = tmp_path / "first.sqlite"
    second = tmp_path / "second.sqlite"
    with (
        TestClient(create_app(AppConfig(first))) as left,
        TestClient(create_app(AppConfig(second))) as right,
    ):
        for client in (left, right):
            health = client.get("/health")
            assert health.status_code == 200 and health.json() == {"status": "ok"}
        response = left.post("/api/v1/auth/signup", json={
            "email": "isolation@example.org", "password": "Synthetic Isolation Password", "role": "Student",
        })
        assert response.status_code == 201
        headers = {"Authorization": f"Bearer {response.json()['token']}"}
        assert left.get("/api/v1/students/me/dashboard", headers=headers).status_code == 200
        assert right.get("/api/v1/students/me/dashboard", headers=headers).status_code == 401
    with TestClient(create_app(AppConfig(first))) as reopened:
        assert reopened.get("/api/v1/students/me/dashboard", headers=headers).status_code == 200
