import sqlite3
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Event

import pytest
from fastapi.testclient import TestClient
from httpx import ReadError
from test_applications import START, apply, internship, register, stored
from test_applications import application_app as application_app
from test_catalogue import moderator_headers

from app.clock import Clock, format_utc
from app.config import AppConfig
from app.data.notifications import latest_owned_unread
from app.data.uow import WriteTransaction, read_transaction, write_transaction
from app.main import create_app

DASHBOARD = "/api/v1/students/me/dashboard"
MARK_READ = "/api/v1/students/me/notifications/{notification_id}/mark-read"


def _accept(client, path, company, student):
    identifier = internship(client, path, company, deadline="2026-07-01")
    submitted = apply(client, student, identifier, "Submitted")
    assert submitted.status_code == 201
    reference = submitted.json()["application_reference"]
    endpoint = f"/api/v1/companies/me/internships/{identifier}/candidates/{reference}/status-commands"
    for source, target in (
        ("Submitted", "Under Review"), ("Under Review", "Interview"), ("Interview", "Accepted"),
    ):
        response = client.post(endpoint, headers=company, json={
            "expected_status": source, "target_status": target,
        })
        assert response.status_code == 200
    return submitted.json() | {"application_status": "Accepted"}


def _notices(path):
    with read_transaction(path) as connection:
        return [dict(row) for row in connection.execute("SELECT * FROM accepted_notification ORDER BY id")]


def _latest(notification_id, application):
    reference = application["application_reference"]
    return {
        "notification_id": notification_id, "application_reference": reference,
        "internship_title": application["internship_title"],
        "application_details_url": f"/api/v1/students/me/applications/{reference}",
    }


@pytest.fixture
def notice(application_app):
    client, path, company, student, wall = application_app
    application = _accept(client, path, company, student)
    rows = _notices(path)
    assert len(rows) == 1 and rows[0]["read_at"] is None
    identifier = rows[0]["id"]
    return client, path, company, student, wall, application, identifier


def test_dashboard_empty_owned_order_and_latest_unread(application_app):
    client, path, company, student, wall = application_app
    empty = client.get(DASHBOARD, headers=student)
    assert empty.status_code == 200
    assert empty.json() == {"applications": [], "unread_count": 0, "latest_unread": None}
    another = register(client, "other-notice@example.org", "Student")
    first = _accept(client, path, company, student)
    second = _accept(client, path, company, student)
    _accept(client, path, company, another)
    third = _accept(client, path, company, student)
    with write_transaction(path) as transaction:
        transaction.connection.execute(
            "UPDATE accepted_notification SET created_at = ? WHERE id = ?",
            (format_utc(START - timedelta(seconds=1)), 4),
        )
        transaction.commit()
    before = stored(path), _notices(path)
    dashboard = client.get(DASHBOARD, headers=student)
    assert dashboard.status_code == 200 and dashboard.headers["cache-control"] == "no-store"
    assert dashboard.json() == {
        "applications": [first, second, third], "unread_count": 3, "latest_unread": _latest(2, second),
    }
    link = dashboard.json()["latest_unread"]["application_details_url"]
    assert client.get(link, headers=student).status_code == 200
    assert client.get(DASHBOARD, headers=student).json() == dashboard.json()
    assert (stored(path), _notices(path)) == before

    wall[0] += timedelta(seconds=1)
    result = client.post(MARK_READ.format(notification_id=2), headers=student)
    assert result.status_code == 200 and result.headers["cache-control"] == "no-store"
    assert result.json() == {"notification_id": 2, "read_at": format_utc(wall[0])}
    after_read = _notices(path)
    wall[0] += timedelta(seconds=1)
    repeated = client.post(MARK_READ.format(notification_id=2), headers=student)
    assert repeated.status_code == 200 and repeated.json() == result.json()
    assert client.get(DASHBOARD, headers=student).json() == {
        "applications": [first, second, third], "unread_count": 2, "latest_unread": _latest(1, first),
    }
    assert stored(path) == before[0] and _notices(path) == after_read


def test_notification_errors_keep_ownership_and_no_side_effects(notice):
    client, path, company, student, wall, application, identifier = notice
    other = register(client, "foreign-notice@example.org", "Student")
    moderator = moderator_headers(client, path, Clock(lambda: wall[0]))
    endpoint = MARK_READ.format(notification_id=identifier)
    before = stored(path), _notices(path)
    cases = (
        (endpoint, {}, 401, "AUTH_REQUIRED"),
        (endpoint, {"Authorization": "Bearer invalid"}, 401, "AUTH_REQUIRED"),
        (endpoint, company, 403, "ROLE_FORBIDDEN"),
        (endpoint, moderator, 403, "ROLE_FORBIDDEN"),
        (endpoint + "?unexpected=1", other, 404, "NOT_FOUND"),
        (MARK_READ.format(notification_id=99999), student, 404, "NOT_FOUND"),
        (MARK_READ.format(notification_id="01"), student, 422, "VALIDATION_ERROR"),
        (MARK_READ.format(notification_id=0), student, 422, "VALIDATION_ERROR"),
        (MARK_READ.format(notification_id=2**63), student, 422, "VALIDATION_ERROR"),
        (endpoint + "?unexpected=1", student, 422, "VALIDATION_ERROR"),
    )
    for url, headers, status, code in cases:
        response = client.post(url, headers=headers)
        assert (response.status_code, response.json()["code"]) == (status, code)
        assert set(response.json()) == {"code", "message"}
        assert application["application_reference"] not in response.text
    assert client.post(endpoint, headers=other, json={}).status_code == 404
    assert client.post(endpoint, headers=student, json={}).status_code == 422
    assert client.get(DASHBOARD).status_code == 401
    assert client.get(DASHBOARD, headers=company).status_code == 403
    assert client.get(DASHBOARD, headers=moderator).status_code == 403
    assert client.get(DASHBOARD + "?unexpected=1", headers=student).status_code == 422
    assert client.request("GET", DASHBOARD, headers=student, json={}).status_code == 422
    assert client.get(DASHBOARD, headers=other).json() == {
        "applications": [], "unread_count": 0, "latest_unread": None,
    }
    assert (stored(path), _notices(path)) == before


def test_dashboard_keeps_applications_and_notices_in_one_snapshot(notice, monkeypatch):
    client, path, _, student, wall, application, _ = notice
    changed = Event()
    release_writer = Event()

    def write_read_at():
        with write_transaction(path) as transaction:
            transaction.connection.execute(
                "UPDATE accepted_notification SET read_at = ?", (format_utc(wall[0]),),
            )
            changed.set()
            assert release_writer.wait(timeout=10)
            transaction.commit()

    with ThreadPoolExecutor(max_workers=1) as pool:
        pending = []

        def read_during_update(connection, student_id):
            assert connection.in_transaction
            assert connection.execute("PRAGMA query_only").fetchone()[0] == 1
            pending.append(pool.submit(write_read_at))
            assert changed.wait(timeout=10)
            return latest_owned_unread(connection, student_id)

        with monkeypatch.context() as patch:
            patch.setattr("app.services.notifications.latest_owned_unread", read_during_update)
            try:
                first = client.get(DASHBOARD, headers=student)
            finally:
                release_writer.set()
        assert len(pending) == 1
        pending[0].result(timeout=10)
    assert first.status_code == 200 and first.json()["unread_count"] == 1
    assert first.json()["applications"] == [application]
    assert client.get(DASHBOARD, headers=student).json() == {
        "applications": [application], "unread_count": 0, "latest_unread": None,
    }


@pytest.mark.parametrize("failure", ["confirmed", "unknown", "response-loss"])
def test_rec_mr_dashboard_recovery_after_independent_failures(notice, monkeypatch, failure):
    client, path, _, student, wall, application, identifier = notice
    endpoint = MARK_READ.format(notification_id=identifier)
    original_applications = stored(path)
    wall[0] += timedelta(seconds=1)
    first_time = format_utc(wall[0])
    real_commit = WriteTransaction.commit
    attempts = []

    def commit_hook(transaction):
        attempts.append(True)
        if failure == "confirmed":
            assert transaction.connection.in_transaction
            raise sqlite3.OperationalError("synthetic confirmed failure")
        real_commit(transaction)
        if failure == "unknown":
            raise sqlite3.OperationalError("synthetic acknowledgement loss")

    async def lose_response(scope, receive, send):
        async def discard_success(message):
            if message["type"] == "http.response.start":
                assert message["status"] == 200
                raise ReadError("synthetic response loss")
            await send(message)

        await client.app(scope, receive, discard_success)

    with monkeypatch.context() as patch:
        patch.setattr(WriteTransaction, "commit", commit_hook)
        if failure == "response-loss":
            lost = TestClient(lose_response)
            try:
                with pytest.raises(ReadError, match="synthetic response loss"):
                    lost.post(endpoint, headers=student)
            finally:
                lost.close()
        else:
            response = client.post(endpoint, headers=student)
            code = "INTERNAL_ERROR" if failure == "confirmed" else "COMMIT_OUTCOME_UNKNOWN"
            assert response.status_code == 500 and response.json()["code"] == code
            assert "synthetic" not in response.text
        recovered = client.get(DASHBOARD, headers=student)
        assert attempts == [True]
    assert recovered.status_code == 200
    unread = failure == "confirmed"
    assert recovered.json() == {
        "applications": [application], "unread_count": int(unread),
        "latest_unread": _latest(identifier, application) if unread else None,
    }
    notices = _notices(path)
    assert len(notices) == 1 and notices[0]["read_at"] == (None if unread else first_time)
    wall[0] += timedelta(seconds=1)
    expected_time = format_utc(wall[0]) if unread else first_time
    explicit = client.post(endpoint, headers=student)
    assert explicit.status_code == 200
    assert explicit.json() == {"notification_id": identifier, "read_at": expected_time}
    assert client.post(endpoint, headers=student).json() == explicit.json()
    assert client.get(DASHBOARD, headers=student).json()["latest_unread"] is None
    assert _notices(path) == [notices[0] | {"read_at": expected_time}]
    assert stored(path) == original_applications


def test_notification_state_survives_restart_and_fresh_login(notice):
    _, path, _, student, wall, application, identifier = notice
    before = stored(path)
    with TestClient(create_app(AppConfig(path), clock=Clock(lambda: wall[0]))) as restarted:
        login = restarted.post("/api/v1/auth/login", json={
            "email": "student@example.org", "password": "Synthetic Application Password",
        })
        assert login.status_code == 200
        headers = {"Authorization": f"Bearer {login.json()['token']}"}
        assert headers != student
        dashboard = restarted.get(DASHBOARD, headers=headers)
        assert dashboard.status_code == 200 and dashboard.json() == {
            "applications": [application], "unread_count": 1, "latest_unread": _latest(identifier, application),
        }
        marked = restarted.post(MARK_READ.format(notification_id=identifier), headers=headers)
        assert marked.status_code == 200
        mark = marked.json()
    with TestClient(create_app(AppConfig(path), clock=Clock(lambda: wall[0]))) as reopened:
        dashboard = reopened.get(DASHBOARD, headers=headers)
        assert dashboard.status_code == 200 and dashboard.json() == {
            "applications": [application], "unread_count": 0, "latest_unread": None,
        }
        assert reopened.post(MARK_READ.format(notification_id=identifier), headers=headers).json() == mark
    assert len(_notices(path)) == 1 and _notices(path)[0]["read_at"] == mark["read_at"]
    assert stored(path) == before


def test_notification_openapi_contract(application_app):
    client, *_ = application_app
    document = client.get("/openapi.json").json()
    for path, method, operation_id, schema, errors in (
        (DASHBOARD, "get", "getDashboard", "DashboardRepresentation", {"401", "403", "422", "500"}),
        (MARK_READ, "post", "markNotificationRead", "NotificationReadResult", {"401", "403", "404", "422", "500"}),
    ):
        operation = document["paths"][path][method]
        assert operation["operationId"] == operation_id
        assert operation["security"] == [{"HTTPBearer": []}]
        assert "requestBody" not in operation
        assert set(operation["responses"]) == errors | {"200"}
        assert operation["responses"]["200"]["content"]["application/json"]["schema"] == {
            "$ref": f"#/components/schemas/{schema}",
        }
    assert document["paths"][MARK_READ]["post"]["parameters"] == [{
        "name": "notification_id", "in": "path", "required": True,
        "schema": {"type": "integer", "minimum": 1, "maximum": 2**63 - 1},
    }]
    assert not document["paths"][DASHBOARD]["get"].get("parameters")
    schemas = document["components"]["schemas"]
    for name, fields in (
        ("DashboardRepresentation", {"applications", "unread_count", "latest_unread"}),
        ("NotificationRepresentation", {
            "notification_id", "application_reference", "internship_title", "application_details_url",
        }),
        ("NotificationReadResult", {"notification_id", "read_at"}),
    ):
        schema = schemas[name]
        assert schema["additionalProperties"] is False
        assert set(schema["required"]) == set(schema["properties"]) == fields
