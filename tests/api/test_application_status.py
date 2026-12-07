import sqlite3
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier

import pytest
from test_applications import MANAGEMENT, START, apply, internship, register, stored
from test_applications import application_app as application_app

from app.clock import format_utc
from app.data.uow import WriteTransaction, read_transaction, write_transaction
from app.services.applications import ApplicationService

COMMAND = {"expected_status": "Draft", "target_status": "Submitted"}


def transition_snapshot(path):
    with read_transaction(path) as connection:
        return tuple(
            [dict(row) for row in connection.execute(query)]
            for query in (
                "SELECT * FROM application ORDER BY id",
                "SELECT * FROM application_status_history ORDER BY id",
                "SELECT * FROM accepted_notification ORDER BY id",
                "SELECT * FROM internship ORDER BY id",
                "SELECT * FROM internship_status_history ORDER BY id",
            )
        )


@pytest.fixture
def draft(application_app):
    client, path, company, student, wall = application_app
    identifier = internship(client, path, company)
    created = apply(client, student, identifier)
    assert created.status_code == 201
    reference = created.json()["application_reference"]
    url = f"/api/v1/students/me/applications/{reference}/status-commands"
    return client, path, company, student, wall, identifier, url


def test_submit_preserves_reference_and_records_timestamp_once(draft):
    client, path, _, student, _, identifier, url = draft
    original, initial_history = stored(path)
    response = client.post(url, headers=student, json=COMMAND)
    assert response.status_code == 200
    assert response.headers["cache-control"] == "no-store"
    timestamp = format_utc(START)
    assert response.json() == {
        "application_reference": original[0]["reference"],
        "application_status": "Submitted",
        "internship_id": identifier,
        "internship_title": "Backend",
        "company_name": "Example Company",
        "submitted_at": timestamp,
    }
    rows, history = stored(path)
    assert rows == [original[0] | {
        "status": "Submitted", "submitted_at": timestamp, "updated_at": timestamp,
    }]
    assert history[0] == initial_history[0]
    assert history[1:] == [{
        "id": 2, "application_id": rows[0]["id"], "previous_status": "Draft",
        "new_status": "Submitted", "changed_at": timestamp, "initiator_role": "Student",
    }]
    repeated = client.post(url, headers=student, json=COMMAND)
    assert repeated.status_code == 409 and repeated.json()["code"] == "STALE_STATE"
    assert stored(path) == (rows, history)


def test_owned_draft_cannot_transition_to_accepted(draft):
    client, path, _, student, wall, _, url = draft
    before = transition_snapshot(path)
    assert before[0][0]["status"] == "Draft"
    assert before[2] == []
    wall[0] += timedelta(seconds=1)

    response = client.post(url, headers=student, json=COMMAND | {"target_status": "Accepted"})

    assert response.status_code == 409
    assert response.json()["code"] == "STATE_CONFLICT"
    assert transition_snapshot(path) == before


def test_access_validation_and_state_priority(draft):
    client, path, company, student, _, _, url = draft
    other = register(client, "other@example.org", "Student")
    before = stored(path)
    cases = [
        (url, {}, COMMAND, 401, "AUTH_REQUIRED"),
        (url, company, COMMAND, 403, "ROLE_FORBIDDEN"),
        (url, other, {}, 404, "NOT_FOUND"),
        (url.replace("APP-000001", "APP-000099"), student, COMMAND, 404, "NOT_FOUND"),
        (url.replace("APP-000001", "APP-0000001"), student, COMMAND, 422, "VALIDATION_ERROR"),
        (url + "?target_status=Submitted", student, COMMAND, 422, "VALIDATION_ERROR"),
        (url, student, {}, 422, "VALIDATION_ERROR"),
        (url, student, COMMAND | {"target_status": "Unknown"}, 422, "VALIDATION_ERROR"),
        (url, student, COMMAND | {"submitted_at": None}, 422, "VALIDATION_ERROR"),
        (url, student, COMMAND | {"target_status": "Withdrawn"}, 409, "STATE_CONFLICT"),
        (url, student, COMMAND | {"target_status": "Draft"}, 409, "STATE_CONFLICT"),
        (url, student, {"expected_status": "Submitted", "target_status": "Withdrawn"},
         409, "STALE_STATE"),
    ]
    for endpoint, headers, payload, status, code in cases:
        response = client.post(endpoint, headers=headers, json=payload)
        assert (response.status_code, response.json()["code"]) == (status, code)
    assert stored(path) == before


@pytest.mark.parametrize("close_first", [False, True])
def test_committed_close_and_submit_order(draft, close_first):
    client, path, company, student, wall, identifier, url = draft
    before = stored(path)
    if not close_first:
        assert client.post(url, headers=student, json=COMMAND).status_code == 200
        before = stored(path)
    closed = client.post(
        f"{MANAGEMENT}/{identifier}/commands", headers=company,
        json={"action": "close", "expected_status": "Published"},
    )
    assert closed.status_code == 200
    if close_first:
        wall[0] += timedelta(microseconds=1)
        response = client.post(url, headers=student, json=COMMAND)
        assert response.status_code == 409 and response.json()["code"] == "APPLY_CLOSED"
    assert stored(path) == before


def test_submit_after_kyiv_deadline_leaves_draft_unchanged(draft):
    client, path, _, student, wall, _, url = draft
    wall[0] += timedelta(microseconds=1)
    before = stored(path)
    response = client.post(url, headers=student, json=COMMAND)
    assert response.status_code == 409 and response.json()["code"] == "APPLY_EXPIRED"
    assert stored(path) == before


def test_concurrent_close_and_submit_preserve_committed_order(draft):
    client, path, company, student, _, identifier, url = draft
    before = stored(path)
    barrier = Barrier(2, timeout=10)

    def submit():
        barrier.wait()
        return client.post(url, headers=student, json=COMMAND)

    def close():
        barrier.wait()
        return client.post(
            f"{MANAGEMENT}/{identifier}/commands", headers=company,
            json={"action": "close", "expected_status": "Published"},
        )

    with ThreadPoolExecutor(max_workers=2) as pool:
        submission = pool.submit(submit)
        closure = pool.submit(close)
        assert closure.result().status_code == 200
        response = submission.result()
    if response.status_code == 200:
        rows, history = stored(path)
        assert [row["status"] for row in rows] == ["Submitted"]
        assert [event["new_status"] for event in history] == ["Draft", "Submitted"]
    else:
        assert response.status_code == 409 and response.json()["code"] == "APPLY_CLOSED"
        assert stored(path) == before


@pytest.mark.parametrize(
    ("blocking", "code"), [("Accepted", "APPLY_ACCEPTED"), ("Submitted", "APPLY_ACTIVE")],
)
def test_submit_excludes_own_draft_and_applies_pair_guard(draft, monkeypatch, blocking, code):
    client, path, _, student, _, _, url = draft
    before = stored(path)
    own = before[0][0]

    def other_blocker(connection, student_id, internship_id, *, exclude_id):
        assert (student_id, internship_id, exclude_id) == (
            own["student_id"], own["internship_id"], own["id"],
        )
        return blocking

    # A healthy database's partial unique index prevents this combination.
    monkeypatch.setattr("app.services.applications.find_blocking_application_status", other_blocker)
    response = client.post(url, headers=student, json=COMMAND)
    assert response.status_code == 409 and response.json()["code"] == code
    assert stored(path) == before


def test_session_revocation_between_preflight_and_write(draft, monkeypatch):
    client, path, _, student, _, _, url = draft
    before = stored(path)
    check_owned = ApplicationService.check_owned

    def revoke(service, student_id, reference):
        check_owned(service, student_id, reference)
        with write_transaction(path) as transaction:
            transaction.connection.execute(
                "UPDATE session SET revoked_at = ? WHERE user_id = ?",
                (format_utc(START), student_id),
            )
            transaction.commit()

    monkeypatch.setattr(ApplicationService, "check_owned", revoke)
    response = client.post(url, headers=student, json=COMMAND)
    assert response.status_code == 401 and response.json()["code"] == "AUTH_REQUIRED"
    assert stored(path) == before


def test_concurrent_submit_commits_once(draft):
    client, path, _, student, _, _, url = draft
    barrier = Barrier(2, timeout=10)

    def submit():
        barrier.wait()
        return client.post(url, headers=student, json=COMMAND)

    with ThreadPoolExecutor(max_workers=2) as pool:
        first = pool.submit(submit)
        second = pool.submit(submit)
        winner, loser = sorted((first.result(), second.result()), key=lambda r: r.status_code)
    assert winner.status_code == 200
    assert loser.status_code == 409 and loser.json()["code"] == "STALE_STATE"
    rows, events = stored(path)
    assert [row["status"] for row in rows] == ["Submitted"]
    assert [event["new_status"] for event in events] == ["Draft", "Submitted"]


def test_history_failure_rolls_back_submit(draft):
    client, path, _, student, _, _, url = draft
    before = stored(path)
    with write_transaction(path) as transaction:
        transaction.connection.execute("""
            CREATE TRIGGER reject_submit_history BEFORE INSERT ON application_status_history
            WHEN NEW.new_status = 'Submitted'
            BEGIN SELECT RAISE(ABORT, 'synthetic history failure'); END
        """)
        transaction.commit()
    response = client.post(url, headers=student, json=COMMAND)
    assert response.status_code == 500 and response.json()["code"] == "INTERNAL_ERROR"
    assert "synthetic history failure" not in response.text
    assert stored(path) == before


def test_unknown_commit_does_not_repeat_submit(draft, monkeypatch):
    client, path, _, student, _, _, url = draft
    commit = WriteTransaction.commit
    attempts = []

    def fail_after_commit(transaction):
        attempts.append(1)
        commit(transaction)
        raise sqlite3.OperationalError("synthetic commit failure")

    monkeypatch.setattr(WriteTransaction, "commit", fail_after_commit)
    response = client.post(url, headers=student, json=COMMAND)
    assert response.status_code == 500 and response.json()["code"] == "COMMIT_OUTCOME_UNKNOWN"
    assert "synthetic commit failure" not in response.text
    assert attempts == [1]
    rows, events = stored(path)
    assert [row["status"] for row in rows] == ["Submitted"]
    assert [event["new_status"] for event in events] == ["Draft", "Submitted"]
