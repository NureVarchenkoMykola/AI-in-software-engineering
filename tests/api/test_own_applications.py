import sqlite3
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Event

import pytest
from fastapi.testclient import TestClient
from httpx import ReadError
from test_application_status import COMMAND, transition_snapshot
from test_application_status import draft as draft
from test_applications import START, apply, internship, register, stored
from test_applications import application_app as application_app

from app.clock import format_utc
from app.data.applications import submit_draft
from app.data.history import insert_application_event, list_application_events
from app.data.uow import WriteTransaction, write_transaction

OWN_APPLICATIONS = "/api/v1/students/me/applications"


def test_own_list_orders_all_statuses_and_filters_only_owned_rows(application_app):
    client, path, company, student, _ = application_app
    other = register(client, "other-list@example.org", "Student")
    foreign_only = internship(client, path, company)
    assert apply(client, other, foreign_only).status_code == 201
    expected = []
    for status in ("Draft", "Submitted", "Under Review", "Interview", "Accepted", "Rejected", "Withdrawn"):
        identifier = internship(client, path, company)
        initial = "Draft" if status == "Draft" else "Submitted"
        response = apply(client, student, identifier, initial)
        assert response.status_code == 201
        representation = response.json()
        if status != initial:
            with write_transaction(path) as transaction:
                transaction.connection.execute(
                    "UPDATE application SET status = ? WHERE reference = ?",
                    (status, representation["application_reference"]),
                )
                transaction.commit()
        expected.append(representation | {"application_status": status})
    before = stored(path)
    response = client.get(OWN_APPLICATIONS, headers=student)
    assert response.status_code == 200 and response.headers["cache-control"] == "no-store"
    assert response.json() == expected
    for identifier, rows in (
        (expected[2]["internship_id"], [expected[2]]), (foreign_only, []), (99999, []),
    ):
        response = client.get(OWN_APPLICATIONS, headers=student, params={"internship_id": identifier})
        assert response.status_code == 200 and response.json() == rows
    assert stored(path) == before


@pytest.mark.parametrize("query", [
    "internship_id=0", "internship_id=-1", "internship_id=9223372036854775808",
    "internship_id=", "internship_id=1.5", "internship_id=1&internship_id=2", "unknown=1",
])
def test_own_list_rejects_invalid_query_after_role_check(application_app, query):
    client, path, company, student, _ = application_app
    before = stored(path)
    endpoint = f"{OWN_APPLICATIONS}?{query}"
    assert client.get(endpoint).status_code == 401
    assert client.get(endpoint, headers=company).status_code == 403
    response = client.get(endpoint, headers=student)
    assert response.status_code == 422 and response.json()["code"] == "VALIDATION_ERROR"
    assert stored(path) == before


def test_own_list_openapi_and_empty_response(application_app):
    client, _, _, student, _ = application_app
    response = client.get(OWN_APPLICATIONS, headers=student)
    assert response.status_code == 200 and response.json() == []
    operation = client.get("/openapi.json").json()["paths"][OWN_APPLICATIONS]["get"]
    assert operation["operationId"] == "listOwnApplications"
    assert operation["parameters"] == [{
        "name": "internship_id", "in": "query", "required": False,
        "schema": {"type": "integer", "minimum": 1, "maximum": 2**63 - 1},
    }]
    assert "requestBody" not in operation
    assert set(operation["responses"]) == {"200", "401", "403", "422", "500"}
    schema = operation["responses"]["200"]["content"]["application/json"]["schema"]
    assert schema["type"] == "array"
    assert schema["items"] == {"$ref": "#/components/schemas/StudentApplicationRepresentation"}


def test_own_details_default_explicit_and_access(draft):
    client, path, company, student, _, _, command_url = draft
    endpoint = command_url.removesuffix("/status-commands")
    other = register(client, "other-details@example.org", "Student")
    before = stored(path)
    response = client.get(endpoint, headers=student)
    assert response.status_code == 200 and response.headers["cache-control"] == "no-store"
    assert response.json() == client.get(endpoint + "?view=details", headers=student).json()
    assert response.json() == client.get(endpoint + "?view=resume", headers=student).json()
    assert client.get(endpoint).status_code == 401
    assert client.get(endpoint, headers=company).status_code == 403
    assert client.get(endpoint + "?view=invalid", headers=other).status_code == 404
    assert client.get(f"{OWN_APPLICATIONS}/APP-999999", headers=student).status_code == 404
    assert client.get(f"{OWN_APPLICATIONS}/APP-000000", headers=student).status_code == 422
    assert client.get(endpoint + "?view=invalid", headers=student).status_code == 422
    assert client.get(endpoint + "?view=details&view=details", headers=student).status_code == 422
    assert stored(path) == before


def test_own_details_reads_status_and_history_from_one_snapshot(draft, monkeypatch):
    client, path, _, student, _, _, command_url = draft
    application = stored(path)[0][0]
    changed = Event()
    release_writer = Event()
    timestamp = format_utc(START)

    def write_submit():
        with write_transaction(path) as transaction:
            connection = transaction.connection
            updated = submit_draft(connection, application["student_id"], application["id"], timestamp)
            assert updated is not None
            insert_application_event(connection, application["id"], "Draft", "Submitted", timestamp, "Student")
            changed.set()
            assert release_writer.wait(timeout=10)
            transaction.commit()

    with ThreadPoolExecutor(max_workers=1) as pool:
        def read_during_submit(connection, identifier):
            future = pool.submit(write_submit)
            pending.append(future)
            assert changed.wait(timeout=10)
            return list_application_events(connection, identifier)

        pending = []
        endpoint = command_url.removesuffix("/status-commands")
        with monkeypatch.context() as patch:
            patch.setattr("app.services.applications.list_application_events", read_during_submit)
            try:
                response = client.get(endpoint, headers=student)
            finally:
                release_writer.set()
        assert len(pending) == 1
        pending[0].result(timeout=10)

    assert response.status_code == 200 and response.json()["application_status"] == "Draft"
    assert [event["new_status"] for event in response.json()["history"]] == ["Draft"]
    latest = client.get(endpoint, headers=student)
    assert latest.status_code == 200 and latest.json()["application_status"] == "Submitted"
    assert [event["new_status"] for event in latest.json()["history"]] == ["Draft", "Submitted"]


def test_details_project_connected_persisted_history_without_writes(application_app):
    client, path, company, student, wall = application_app
    internship_id = internship(client, path, company, deadline="2026-07-01")
    created = apply(client, student, internship_id)
    assert created.status_code == 201
    reference = created.json()["application_reference"]
    details_url = f"{OWN_APPLICATIONS}/{reference}"
    company_url = (
        f"/api/v1/companies/me/internships/{internship_id}/candidates/{reference}/status-commands"
    )
    initial_time = format_utc(wall[0])
    wall[0] += timedelta(seconds=1)
    submit_time = format_utc(wall[0])
    assert client.post(f"{details_url}/status-commands", headers=student, json=COMMAND).status_code == 200
    company_times = []
    for source, target in (("Submitted", "Under Review"), ("Under Review", "Interview")):
        wall[0] += timedelta(seconds=1)
        company_times.append(format_utc(wall[0]))
        response = client.post(
            company_url, headers=company, json={"expected_status": source, "target_status": target},
        )
        assert response.status_code == 200

    before = transition_snapshot(path)
    rows, history = before[:2]
    assert rows[0]["status"] == "Interview"
    assert [event["application_id"] for event in history] == [rows[0]["id"]] * 4
    assert [
        (event["previous_status"], event["new_status"], event["changed_at"], event["initiator_role"])
        for event in history
    ] == [
        (None, "Draft", initial_time, "Student"),
        ("Draft", "Submitted", submit_time, "Student"),
        ("Submitted", "Under Review", company_times[0], "Company Representative"),
        ("Under Review", "Interview", company_times[1], "Company Representative"),
    ]

    details = client.get(details_url, headers=student)

    assert details.status_code == 200
    assert details.json()["application_status"] == "Interview"
    assert details.json()["history"] == [
        {field: event[field] for field in ("new_status", "changed_at", "initiator_role")}
        for event in history
    ]
    assert transition_snapshot(path) == before


def test_rec_su_recovers_committed_submit_through_own_details(draft, monkeypatch):
    client, path, _, student, wall, internship_id, command_url = draft
    before_rows, before_history = stored(path)
    original = before_rows[0]
    with write_transaction(path) as transaction:
        transaction.connection.execute(
            "UPDATE internship SET deadline = ? WHERE id = ?", ("2026-07-01", internship_id),
        )
        transaction.commit()
    wall[0] += timedelta(seconds=1)
    expected_timestamp = format_utc(wall[0])
    real_commit = WriteTransaction.commit
    commits = []

    def fail_after_commit(transaction):
        commits.append(True)
        real_commit(transaction)
        raise sqlite3.OperationalError("synthetic commit acknowledgement loss")

    monkeypatch.setattr(WriteTransaction, "commit", fail_after_commit)
    response = client.post(command_url, headers=student, json=COMMAND)
    assert response.status_code == 500 and response.json()["code"] == "COMMIT_OUTCOME_UNKNOWN"
    assert "synthetic" not in response.text

    recovered = client.get(f"{OWN_APPLICATIONS}/{original['reference']}", headers=student)
    assert recovered.status_code == 200
    assert recovered.json() == {
        "application_reference": original["reference"], "application_status": "Submitted",
        "internship_id": internship_id, "internship_title": "Backend",
        "company_name": "Example Company", "submitted_at": expected_timestamp,
        "can_submit": False, "submit_block_reason": "NOT_DRAFT",
        "history": [
            {"new_status": "Draft", "changed_at": format_utc(START), "initiator_role": "Student"},
            {"new_status": "Submitted", "changed_at": expected_timestamp, "initiator_role": "Student"},
        ],
    }
    rows, history = stored(path)
    assert rows == [original | {
        "status": "Submitted", "submitted_at": expected_timestamp, "updated_at": expected_timestamp,
    }]
    assert history[:-1] == before_history
    assert history[-1] == {
        "id": before_history[-1]["id"] + 1, "application_id": original["id"],
        "previous_status": "Draft", "new_status": "Submitted",
        "changed_at": expected_timestamp, "initiator_role": "Student",
    }
    assert commits == [True]


def test_rec_su_confirmed_precommit_failure_leaves_draft(draft, monkeypatch):
    client, path, _, student, _, _, command_url = draft
    before = stored(path)
    endpoint = command_url.removesuffix("/status-commands")
    initial = client.get(endpoint, headers=student).json()
    attempts = []

    def fail_before_commit(transaction):
        assert transaction.connection.in_transaction
        attempts.append(True)
        raise sqlite3.OperationalError("synthetic confirmed precommit failure")

    monkeypatch.setattr(WriteTransaction, "commit", fail_before_commit)
    response = client.post(command_url, headers=student, json=COMMAND)
    assert response.status_code == 500 and response.json()["code"] == "INTERNAL_ERROR"
    recovered = client.get(endpoint, headers=student)
    assert recovered.status_code == 200 and recovered.json() == initial
    assert initial["application_status"] == "Draft" and initial["submitted_at"] is None
    assert stored(path) == before
    assert attempts == [True]


def test_rec_su_response_loss_recovers_without_resubmitting(draft, monkeypatch):
    client, path, _, student, _, _, command_url = draft
    initial_rows, initial_history = stored(path)
    real_commit = WriteTransaction.commit
    commits = []

    def count_commit(transaction):
        real_commit(transaction)
        commits.append(True)

    async def lose_submit_response(scope, receive, send):
        async def discard_success(message):
            if message["type"] == "http.response.start":
                assert message["status"] == 200
                raise ReadError("synthetic connection loss before first response byte")
            await send(message)

        await client.app(scope, receive, discard_success)

    monkeypatch.setattr(WriteTransaction, "commit", count_commit)
    lost_client = TestClient(lose_submit_response)
    try:
        with pytest.raises(ReadError, match="synthetic connection loss"):
            lost_client.post(command_url, headers=student, json=COMMAND)
    finally:
        lost_client.close()

    recovered = client.get(command_url.removesuffix("/status-commands"), headers=student)
    assert recovered.status_code == 200
    body = recovered.json()
    timestamp = format_utc(START)
    assert body["application_reference"] == initial_rows[0]["reference"]
    assert body["application_status"] == "Submitted" and body["submitted_at"] == timestamp
    assert body["history"] == [
        {"new_status": status, "changed_at": timestamp, "initiator_role": "Student"}
        for status in ("Draft", "Submitted")
    ]
    rows, history = stored(path)
    assert rows == [initial_rows[0] | {
        "status": "Submitted", "submitted_at": timestamp, "updated_at": timestamp,
    }]
    assert history[:-1] == initial_history
    assert (history[-1]["application_id"], history[-1]["previous_status"], history[-1]["new_status"]) == (
        initial_rows[0]["id"], "Draft", "Submitted",
    )
    assert commits == [True]
