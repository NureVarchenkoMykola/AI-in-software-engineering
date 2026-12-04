import socket
import sqlite3
from datetime import UTC, date, datetime, timedelta, timezone
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.clock import Clock, format_utc
from app.config import AppConfig
from app.data.uow import read_transaction
from app.main import create_app

EXPECTED_TABLES = {
    "user_account", "student_profile", "company", "internship", "application",
    "session", "application_status_history", "internship_status_history", "accepted_notification",
}
INTERNAL_ERROR = {"code": "INTERNAL_ERROR", "message": "Внутрішня помилка системи"}


def test_factory_is_lazy_and_lifespan_initializes_database(tmp_path: Path) -> None:
    path = tmp_path / "health.sqlite3"
    app = create_app(AppConfig(path))
    assert isinstance(app, FastAPI)
    assert not path.exists()
    with TestClient(app) as client:
        assert path.is_file()
        with read_transaction(path) as connection:
            rows = connection.execute(
                "SELECT name FROM sqlite_schema WHERE type = 'table' AND name <> 'sqlite_sequence'"
            )
            assert {row[0] for row in rows} == EXPECTED_TABLES
        before = path.read_bytes()
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}
        assert response.headers["cache-control"] == "no-store"
        assert path.read_bytes() == before
    assert app.state.ready is False


def test_health_returns_500_without_lifespan(tmp_path: Path) -> None:
    path = tmp_path / "unstarted.sqlite3"
    client = TestClient(create_app(AppConfig(path)))
    try:
        response = client.get("/health")
        assert response.status_code == 500
        assert response.json() == INTERNAL_ERROR
        assert response.headers["cache-control"] == "no-store"
        assert not path.exists()
    finally:
        client.close()


def test_health_returns_safe_500_when_database_becomes_unavailable(tmp_path: Path) -> None:
    path = tmp_path / "unavailable.sqlite3"
    with TestClient(create_app(AppConfig(path))) as client:
        path.rename(tmp_path / "moved.sqlite3")
        response = client.get("/health")
        assert response.status_code == 500
        assert response.json() == INTERNAL_ERROR
        assert response.headers["cache-control"] == "no-store"
        assert not path.exists()


def test_invalid_database_fails_startup(tmp_path: Path) -> None:
    path = tmp_path / "invalid.sqlite3"
    path.write_bytes(b"synthetic invalid database")
    app = create_app(AppConfig(path))
    with pytest.raises(sqlite3.DatabaseError), TestClient(app):
        pytest.fail("The application started with an invalid database")
    assert app.state.ready is False


def test_openapi_and_swagger_expose_public_health(tmp_path: Path) -> None:
    with TestClient(create_app(AppConfig(tmp_path / "docs.sqlite3"))) as client:
        openapi = client.get("/openapi.json")
        assert openapi.status_code == 200
        operation = openapi.json()["paths"]["/health"]["get"]
        assert operation["operationId"] == "health"
        assert not operation.get("security")
        assert "500" in operation["responses"]
        docs = client.get("/docs")
        assert docs.status_code == 200
        assert "Swagger UI" in docs.text
        assert "/openapi.json" in docs.text


def test_application_instances_are_isolated_and_need_no_external_connection(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    original_connect = socket.socket.connect

    def local_connect(sock: socket.socket, address: tuple[str, int]) -> None:
        if address[0] not in {"127.0.0.1", "::1"}:
            pytest.fail("Unexpected external socket connection")
        original_connect(sock, address)

    monkeypatch.setattr(socket.socket, "connect", local_connect)
    first_path = tmp_path / "first.sqlite3"
    second_path = tmp_path / "second.sqlite3"
    monkeypatch.setenv("SIM_DB_PATH", str(first_path))
    first_app = create_app()
    second_app = create_app(AppConfig(second_path))
    with TestClient(first_app) as first, TestClient(second_app) as second:
        assert first.get("/health").status_code == 200
        assert second.get("/health").status_code == 200
        first_path.rename(tmp_path / "first-moved.sqlite3")
        assert first.get("/health").status_code == 500
        assert second.get("/health").status_code == 200
        assert second_path.is_file()


def test_health_rejects_unexpected_query_and_body(tmp_path: Path) -> None:
    with TestClient(create_app(AppConfig(tmp_path / "input.sqlite3"))) as client:
        responses = [
            client.get("/health?extra=1"),
            client.request("GET", "/health", json={"extra": 1}),
        ]
    for response in responses:
        assert response.status_code == 422
        assert response.json() == {
            "code": "VALIDATION_ERROR",
            "message": "Некоректні вхідні дані",
        }


def test_clock_controls_utc_timestamp_and_kyiv_calendar_date() -> None:
    source_time = datetime(2026, 6, 30, 18, 30, tzinfo=timezone(timedelta(hours=-3)))
    clock = Clock(source=lambda: source_time)
    assert clock.now() == datetime(2026, 6, 30, 21, 30, tzinfo=UTC)
    assert clock.now().tzinfo is UTC
    assert clock.kyiv_date() == date(2026, 7, 1)
    assert format_utc(source_time) == "2026-06-30T21:30:00.000000Z"
    with pytest.raises(ValueError, match="aware"):
        format_utc(datetime(2026, 6, 30))


def test_health_reports_an_unusable_clock_after_successful_startup(tmp_path: Path) -> None:
    readings = iter([datetime(2026, 6, 30, tzinfo=UTC), datetime(2026, 6, 30)])
    app = create_app(AppConfig(tmp_path / "clock.sqlite3"), clock=Clock(lambda: next(readings)))
    with TestClient(app) as client:
        response = client.get("/health")
    assert response.status_code == 500
    assert response.json() == {
        "code": "CLOCK_UNSAFE",
        "message": "Тимчасово неможливо безпечно виконати операцію",
    }
