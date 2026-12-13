import sqlite3
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from pathlib import Path
from threading import Barrier

import pytest
from fastapi.testclient import TestClient

from app.clock import Clock, format_utc
from app.config import AppConfig
from app.data.uow import WriteTransaction, read_transaction, write_transaction
from app.main import create_app
from app.services.applications import ApplicationService

AUTH = "/api/v1/auth"
MANAGEMENT = "/api/v1/companies/me/internships"
START = datetime(2026, 6, 30, 20, 59, 59, 999999, tzinfo=UTC)
FIELDS = {
    "title": "Backend", "direction": "Software", "technology_stack": ["Python"],
    "description": "Training", "responsibilities": "Build an API", "requirements": "Python",
    "places": 2, "location": "Kyiv", "work_format": "Remote", "duration": "4 weeks",
    "mentor_contact": "Synthetic mentor", "deadline": "2026-06-30",
}


@pytest.fixture
def application_app(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    wall = [START]
    monkeypatch.setattr("app.services.auth.monotonic", lambda: (wall[0] - START).total_seconds())
    path = tmp_path / "applications.sqlite3"
    with TestClient(create_app(AppConfig(path), clock=Clock(lambda: wall[0]))) as client:
        company = register(client, "company@example.org", "Company Representative")
        student = register(client, "student@example.org", "Student")
        yield client, path, company, student, wall


def register(client, email, role):
    payload = {"email": email, "password": "Synthetic Application Password", "role": role}
    if role == "Company Representative":
        payload["company_name"] = "Example Company"
    response = client.post(f"{AUTH}/signup", json=payload)
    assert response.status_code == 201
    return {"Authorization": f"Bearer {response.json()['token']}"}


def internship(client, path, company, *, status="Published", **fields):
    response = client.post(MANAGEMENT, headers=company, json=FIELDS | fields)
    assert response.status_code == 201
    identifier = response.json()["internship_id"]
    with write_transaction(path) as transaction:
        transaction.connection.execute(
            "UPDATE internship SET status = ? WHERE id = ?", (status, identifier)
        )
        transaction.commit()
    return identifier


def apply(client, student, identifier, status="Draft"):
    return client.post(
        f"/api/v1/internships/{identifier}/applications", headers=student,
        json={"initial_status": status},
    )


def stored(path):
    with read_transaction(path) as connection:
        return (
            [dict(row) for row in connection.execute("SELECT * FROM application ORDER BY id")],
            [dict(row) for row in connection.execute("SELECT * FROM application_status_history ORDER BY id")],
        )


@pytest.mark.parametrize("initial", ["Draft", "Submitted"])
def test_creation_returns_generated_reference_and_one_initial_event(application_app, initial):
    client, path, company, student, _ = application_app
    identifier = internship(client, path, company)
    response = apply(client, student, identifier, initial)
    timestamp = format_utc(START)
    submitted_at = timestamp if initial == "Submitted" else None
    assert response.status_code == 201
    assert response.headers["cache-control"] == "no-store"
    rows, history = stored(path)
    assert len(rows) == len(history) == 1
    row, event = rows[0], history[0]
    assert response.json() == {
        "application_reference": f"APP-{row['id']:06}",
        "application_status": initial, "internship_id": identifier,
        "internship_title": "Backend", "company_name": "Example Company",
        "submitted_at": submitted_at,
    }
    assert row["reference"] == response.json()["application_reference"]
    assert row["created_at"] == row["updated_at"] == timestamp
    assert row["submitted_at"] == submitted_at
    assert event == {
        "id": 1, "application_id": row["id"], "previous_status": None,
        "new_status": initial, "changed_at": timestamp, "initiator_role": "Student",
    }
    with read_transaction(path) as connection:
        profile = connection.execute(
            "SELECT student_id, full_name, academic_group FROM student_profile"
        ).fetchone()
        assert tuple(profile) == (row["student_id"], None, None)


def test_deadline_and_state_precedence(application_app):
    client, path, company, student, wall = application_app
    active = internship(client, path, company)
    free = internship(client, path, company)
    assert apply(client, student, active).status_code == 201
    assert apply(client, student, active, "Submitted").json()["code"] == "APPLY_ACTIVE"
    wall[0] += timedelta(microseconds=1)
    for identifier in (active, free):
        response = apply(client, student, identifier, "Submitted")
        assert response.status_code == 409 and response.json()["code"] == "APPLY_EXPIRED"
    closed = client.post(
        f"{MANAGEMENT}/{active}/commands", headers=company,
        json={"action": "close", "expected_status": "Published"},
    )
    assert closed.status_code == 200
    assert apply(client, student, active).json()["code"] == "APPLY_CLOSED"
    assert len(stored(path)[0]) == len(stored(path)[1]) == 1


@pytest.mark.parametrize("previous", ["Accepted", "Rejected", "Withdrawn"])
def test_existing_application_status_controls_reapply(application_app, previous):
    client, path, company, student, _ = application_app
    identifier = internship(client, path, company)
    original = apply(client, student, identifier, "Submitted").json()
    with write_transaction(path) as transaction:
        transaction.connection.execute("UPDATE application SET status = ?", (previous,))
        transaction.commit()
    before = stored(path)
    response = apply(client, student, identifier)
    if previous == "Accepted":
        assert response.status_code == 409 and response.json()["code"] == "APPLY_ACCEPTED"
        assert stored(path) == before
    else:
        assert response.status_code == 201
        assert response.json()["application_reference"] != original["application_reference"]
        rows, history = stored(path)
        assert rows[0] == before[0][0]
        assert history[0] == before[1][0]
        assert history[1]["application_id"] == rows[1]["id"]


def test_role_visibility_and_strict_input(application_app):
    client, path, company, student, _ = application_app
    visible = internship(client, path, company)
    url = f"/api/v1/internships/{visible}/applications"
    assert client.post(url, json={}).status_code == 401
    assert client.post(url, headers=company, json={}).status_code == 403
    for status in ("Draft", "Pending Review", "Rejected"):
        hidden = internship(client, path, company, status=status)
        assert apply(client, student, hidden).status_code == 404
    assert apply(client, student, visible + 200).status_code == 404
    assert apply(client, student, 0).status_code == 422
    for value in ({}, {"initial_status": "Rejected"}, {"initial_status": True},
                  {"initial_status": "Draft", "student_id": 1},
                  {"initial_status": "Draft", "submitted_at": None}):
        response = client.post(url, headers=student, json=value)
        assert response.status_code == 422 and response.json()["code"] == "VALIDATION_ERROR"
    assert stored(path) == ([], [])


def test_session_is_rechecked_in_write_transaction(application_app, monkeypatch):
    client, path, company, student, _ = application_app
    identifier = internship(client, path, company)
    original = ApplicationService.check_visible

    def revoke_after_lookup(service, target):
        original(service, target)
        with write_transaction(path) as transaction:
            transaction.connection.execute(
                """UPDATE session SET revoked_at = ?
                   WHERE user_id = (SELECT student_id FROM student_profile)""",
                (format_utc(START),),
            )
            transaction.commit()

    monkeypatch.setattr(ApplicationService, "check_visible", revoke_after_lookup)
    response = apply(client, student, identifier)
    assert response.status_code == 401 and response.json()["code"] == "AUTH_REQUIRED"
    assert stored(path) == ([], [])


def test_simultaneous_draft_and_submitted_are_one_blocking_pair(application_app):
    client, path, company, student, _ = application_app
    identifier = internship(client, path, company)
    barrier = Barrier(2, timeout=10)

    def submit(status):
        barrier.wait()
        return apply(client, student, identifier, status)

    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(submit, status) for status in ("Draft", "Submitted")]
        responses = [future.result(timeout=15) for future in futures]
    assert sorted(response.status_code for response in responses) == [201, 409]
    assert next(item for item in responses if item.status_code == 409).json()["code"] == "APPLY_ACTIVE"
    rows, history = stored(path)
    assert len(rows) == len(history) == 1
    assert history[0]["new_status"] == rows[0]["status"]

    # Bypass the service to verify the database constraint independently.
    with pytest.raises(sqlite3.IntegrityError) as error, write_transaction(path) as transaction:
        transaction.connection.execute(
            """INSERT INTO application(student_id, internship_id, status, created_at, updated_at)
               VALUES (?, ?, 'Draft', ?, ?)""",
            (rows[0]["student_id"], identifier, format_utc(START), format_utc(START)),
        )
    assert error.value.sqlite_errorcode == sqlite3.SQLITE_CONSTRAINT_UNIQUE
    assert stored(path) == (rows, history)


def test_initial_history_error_rolls_back_whole_creation(application_app):
    client, path, company, student, _ = application_app
    identifier = internship(client, path, company)
    with write_transaction(path) as transaction:
        transaction.connection.execute(
            """CREATE TRIGGER reject_initial_application_history
               BEFORE INSERT ON application_status_history
               BEGIN SELECT RAISE(ABORT, 'synthetic history fault'); END"""
        )
        transaction.commit()
    response = apply(client, student, identifier, "Submitted")
    assert response.status_code == 500 and response.json()["code"] == "INTERNAL_ERROR"
    assert stored(path) == ([], [])


def test_close_race_preserves_committed_application_or_blocks_creation(application_app):
    client, path, company, student, _ = application_app
    identifier = internship(client, path, company)
    barrier = Barrier(2, timeout=10)

    def create():
        barrier.wait()
        return apply(client, student, identifier, "Submitted")

    def close():
        barrier.wait()
        return client.post(
            f"{MANAGEMENT}/{identifier}/commands", headers=company,
            json={"action": "close", "expected_status": "Published"},
        )

    with ThreadPoolExecutor(max_workers=2) as pool:
        creation, closing = pool.submit(create), pool.submit(close)
        response, closed = creation.result(timeout=15), closing.result(timeout=15)
    assert closed.status_code == 200 and closed.json()["status"] == "Closed"
    rows, history = stored(path)
    if response.status_code == 201:
        assert len(rows) == len(history) == 1
        assert rows[0]["status"] == history[0]["new_status"] == "Submitted"
        assert rows[0]["reference"] == response.json()["application_reference"]
    else:
        assert response.status_code == 409 and response.json()["code"] == "APPLY_CLOSED"
        assert (rows, history) == ([], [])


def test_unknown_commit_does_not_repeat_application_creation(application_app, monkeypatch):
    client, path, company, student, _ = application_app
    identifier = internship(client, path, company)
    original = WriteTransaction.commit
    attempts = []

    def fail_after_commit(transaction):
        attempts.append(1)
        original(transaction)
        raise sqlite3.OperationalError("synthetic acknowledgement failure")

    monkeypatch.setattr(WriteTransaction, "commit", fail_after_commit)
    response = apply(client, student, identifier, "Submitted")
    assert response.status_code == 500
    assert response.json()["code"] == "COMMIT_OUTCOME_UNKNOWN"
    assert set(response.json()) == {"code", "message"}
    assert attempts == [1]
    rows, history = stored(path)
    assert len(rows) == len(history) == 1
    assert history[0]["application_id"] == rows[0]["id"]


def test_rejected_profile_patch_does_not_prevent_application_draft_creation(
    application_app,
):
    client, path, company, student, wall = application_app
    identifier = internship(
        client, path, company, deadline="2026-07-02"
    )
    profile_url = "/api/v1/students/me/profile"
    profile_query = "SELECT * FROM student_profile ORDER BY student_id"

    # Arrange: capture the initial incomplete profile and student identity.
    initial = client.get(profile_url, headers=student)
    assert initial.status_code == 200

    initial_profile = initial.json()
    assert initial_profile == {
        "full_name": None,
        "academic_group": None,
        "contact_email": None,
        "phone_number": None,
        "skills": [],
        "interests": [],
    }

    with read_transaction(path) as connection:
        account = connection.execute(
            "SELECT id FROM user_account WHERE email = ? AND role = ?",
            ("student@example.org", "Student"),
        ).fetchone()
        assert account is not None
        student_id = account["id"]

        before_profile = [
            dict(row) for row in connection.execute(profile_query)
        ]

    assert len(before_profile) == 1
    assert before_profile[0]["student_id"] == student_id
    assert stored(path) == ([], [])

    # Act 1: reject a valid phone-only PATCH on an incomplete profile.
    wall[0] += timedelta(seconds=1)

    rejected = client.patch(
        profile_url,
        headers=student,
        json={"phone_number": "+380501234567"},
    )

    assert rejected.status_code == 422
    assert rejected.json()["code"] == "PROFILE_INCOMPLETE"

    after_rejection = client.get(profile_url, headers=student)
    assert after_rejection.status_code == 200
    assert after_rejection.json() == initial_profile

    with read_transaction(path) as connection:
        rejected_profile = [
            dict(row) for row in connection.execute(profile_query)
        ]

    assert rejected_profile == before_profile
    assert stored(path) == ([], [])

    # Act 2: create a Draft despite the rejected Profile PATCH.
    wall[0] += timedelta(seconds=1)

    created = apply(client, student, identifier, "Draft")

    assert created.status_code == 201

    rows, history = stored(path)
    assert len(rows) == 1
    assert len(history) == 1

    application = rows[0]
    event = history[0]

    assert application["student_id"] == student_id
    assert application["internship_id"] == identifier
    assert application["status"] == "Draft"
    assert application["submitted_at"] is None

    assert application["reference"] == f"APP-{application['id']:06}"

    assert created.json() == {
        "application_reference": application["reference"],
        "application_status": "Draft",
        "internship_id": identifier,
        "internship_title": "Backend",
        "company_name": "Example Company",
        "submitted_at": None,
    }

    # Assert the initial Application history event.
    expected_time = wall[0].isoformat(
        timespec="microseconds"
    ).replace("+00:00", "Z")

    assert application["created_at"] == expected_time
    assert application["updated_at"] == expected_time

    assert event["application_id"] == application["id"]
    assert event["previous_status"] is None
    assert event["new_status"] == "Draft"
    assert event["initiator_role"] == "Student"
    assert event["changed_at"] == expected_time

    # Assert cross-workflow isolation: Profile is still unchanged.
    final_profile = client.get(profile_url, headers=student)
    assert final_profile.status_code == 200
    assert final_profile.json() == initial_profile

    with read_transaction(path) as connection:
        final_profile_rows = [
            dict(row) for row in connection.execute(profile_query)
        ]

    assert final_profile_rows == before_profile


def test_expired_internship_takes_precedence_over_accepted_application(application_app):
    client, path, company, student, wall = application_app
    identifier = internship(client, path, company)
    submitted = apply(client, student, identifier, "Submitted")
    assert submitted.status_code == 201
    reference = submitted.json()["application_reference"]
    url = f"{MANAGEMENT}/{identifier}/candidates/{reference}/status-commands"
    for source, target in (
        ("Submitted", "Under Review"),
        ("Under Review", "Interview"),
        ("Interview", "Accepted"),
    ):
        result = client.post(
            url, headers=company, json={"expected_status": source, "target_status": target},
        )
        assert result.status_code == 200
        assert result.json()["application_status"] == target

    assert apply(client, student, identifier).json()["code"] == "APPLY_ACCEPTED"
    before = stored(path)
    assert len(before[0]) == 1 and before[0][0]["status"] == "Accepted"
    wall[0] += timedelta(microseconds=1)
    response = apply(client, student, identifier)
    assert response.status_code == 409
    assert response.json()["code"] == "APPLY_EXPIRED"
    assert stored(path) == before
