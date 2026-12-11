import json
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.clock import Clock
from app.config import AppConfig
from app.data.uow import read_transaction, write_transaction
from app.main import create_app

URL = "/api/v1/companies/me/internships"
START = datetime(2026, 12, 4, tzinfo=UTC)
FULL = {
    "title": "Backend", "direction": "Software", "technology_stack": ["Python", "SQL"],
    "description": "Training", "responsibilities": "Build an API", "requirements": "Python",
    "places": 2, "location": "Kyiv", "work_format": "Remote", "duration": "4 weeks",
    "mentor_contact": "Synthetic mentor", "deadline": "2026-12-01",
}


@pytest.fixture
def management(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    wall = [START]
    monkeypatch.setattr("app.services.auth.monotonic", lambda: (wall[0] - START).total_seconds())
    path = tmp_path / "management.sqlite3"
    with TestClient(create_app(AppConfig(path), clock=Clock(lambda: wall[0]))) as client:
        yield client, path, wall


def register(client, email="company@example.org", role="Company Representative"):
    payload = {"email": email, "password": "SyntheticPass!123", "role": role}
    if role == "Company Representative":
        payload["company_name"] = "Example Company"
    response = client.post("/api/v1/auth/signup", json=payload)
    assert response.status_code == 201
    return {"Authorization": f"Bearer {response.json()['token']}"}


def create(client, headers, fields):
    response = client.post(URL, headers=headers, json=fields)
    assert response.status_code == 201
    assert response.headers["cache-control"] == "no-store"
    return response.json()


def stored(path):
    with read_transaction(path) as connection:
        return (
            [tuple(row) for row in connection.execute("SELECT * FROM internship ORDER BY id")],
            [tuple(row) for row in connection.execute("SELECT * FROM internship_status_history ORDER BY id")],
        )


def test_draft_creation_and_exact_owner_projection(management):
    client, path, _ = management
    headers = register(client)
    assert client.get(URL, headers=headers).json() == []
    draft = create(client, headers, {})
    assert draft == dict.fromkeys(FULL) | {
        "internship_id": 1, "company_id": 1, "company_name": "Example Company",
        "status": "Draft", "technology_stack": [], "allowed_actions": ["edit", "applications"],
    }
    complete = create(client, headers, FULL | {"technology_stack": [" Python ", "python", "SQL"]})
    assert complete["technology_stack"] == ["Python", "SQL"]
    assert complete["allowed_actions"] == ["edit", "send_for_review", "applications"]
    assert client.get(f"{URL}/1", headers=headers).json() == draft
    assert client.get(URL, headers=headers).json() == [draft, complete]
    with read_transaction(path) as connection:
        history = connection.execute(
            """SELECT internship_id, previous_status, new_status, changed_at, initiator_role
               FROM internship_status_history ORDER BY id"""
        )
        assert [tuple(row) for row in history] == [
            (identifier, None, "Draft", "2026-12-04T00:00:00.000000Z", "Company Representative")
            for identifier in (1, 2)
        ]


def test_company_rbac_and_ownership(management):
    client, path, _ = management
    owner = register(client)
    foreign = register(client, "other@example.org")
    student = register(client, "student@example.org", "Student")
    draft = create(client, owner, {})
    detail = f"{URL}/{draft['internship_id']}"
    with write_transaction(path) as transaction:
        transaction.connection.execute("UPDATE internship SET status = 'Published'")
        transaction.commit()
    assert client.get(URL, headers=foreign).json() == []
    assert client.get(detail, headers=foreign).status_code == 404
    assert client.patch(detail, headers=foreign, json={"status": "Draft"}).status_code == 404
    assert client.get(f"{URL}/999", headers=owner).json() == client.get(detail, headers=foreign).json()
    assert client.get(f"{URL}/9223372036854775808", headers=owner).status_code == 422
    assert client.get(f"{URL}?company_id=1", headers=owner).status_code == 422
    for method, url in (("GET", URL), ("POST", URL), ("GET", detail), ("PATCH", detail)):
        assert client.request(method, url, headers=student).status_code == 403
        response = client.request(method, url)
        assert response.status_code == 401
        assert response.headers["www-authenticate"] == "Bearer"


@pytest.mark.parametrize("status", ["Draft", "Rejected", "Pending Review", "Published", "Closed"])
def test_patch_state_guard_and_rejected_comment(management, status):
    client, path, _ = management
    headers = register(client)
    draft = create(client, headers, FULL)
    detail = f"{URL}/{draft['internship_id']}"
    with write_transaction(path) as transaction:
        transaction.connection.execute(
            "UPDATE internship SET status = ?, last_rejection_comment = ?, last_rejected_snapshot = ?",
            (status, "Provide more detail", json.dumps(FULL)),
        )
        transaction.commit()
    result = client.get(detail, headers=headers).json()
    if status == "Rejected":
        assert result["last_rejection_comment"] == "Provide more detail"
        assert result["allowed_actions"] == ["edit", "applications"]
    else:
        assert "last_rejection_comment" not in result
    assert "last_rejected_snapshot" not in result and "review_revision" not in result
    before = stored(path)
    invalid = client.patch(detail, headers=headers, json={"places": True})
    assert invalid.status_code == 422
    response = client.patch(detail, headers=headers, json={"title": "Updated"})
    if status in ("Draft", "Rejected"):
        assert response.status_code == 200
        assert response.json()["title"] == "Updated"
        assert response.json()["status"] == status
        assert response.json()["allowed_actions"] == ["edit", "send_for_review", "applications"]
        rows, history = stored(path)
        assert history == before[1]
        assert rows[0][15:19] == before[0][0][15:19]
    else:
        assert response.status_code == 409
        assert response.json()["code"] == "STATE_CONFLICT"
        assert stored(path) == before


@pytest.mark.parametrize("payload", [
    {"title": "x" * 151}, {"direction": 1}, {"places": True}, {"places": 0},
    {"places": 2**63}, {"places": 1.0}, {"technology_stack": None},
    {"technology_stack": ["x"] * 51}, {"technology_stack": [" "], "title": "Ignored"},
    {"work_format": ""}, {"work_format": "remote"}, {"deadline": "2026-02-29"},
    {"deadline": " "}, {"mentor_contact": "x" * 201}, {"status": "Draft"}, {"company_id": 42},
    {"review_revision": 1}, {"unknown": "field"},
])
def test_invalid_create_and_patch_do_not_change_database(management, payload):
    client, path, _ = management
    headers = register(client)
    draft = create(client, headers, FULL)
    before = stored(path)
    for method, url in (("POST", URL), ("PATCH", f"{URL}/{draft['internship_id']}")):
        response = client.request(method, url, headers=headers, json=payload)
        assert response.status_code == 422
        assert response.json()["code"] == "VALIDATION_ERROR"
    assert stored(path) == before


def test_patch_noop_and_omission_null_and_empty_semantics(management):
    client, path, wall = management
    headers = register(client)
    draft = create(client, headers, FULL)
    detail = f"{URL}/{draft['internship_id']}"
    before = stored(path)
    wall[0] += timedelta(seconds=5)
    assert client.patch(detail, headers=headers, json={}).status_code == 422
    noop = client.patch(
        detail, headers=headers, json={"title": " Backend ", "technology_stack": [" Python ", "python", "SQL"]}
    )
    assert noop.status_code == 200 and noop.json() == draft
    assert stored(path) == before
    changes = {"title": None, "location": " ", "places": None, "technology_stack": []}
    response = client.patch(detail, headers=headers, json=changes)
    assert response.status_code == 200
    assert response.json() == draft | changes | {
        "location": None, "allowed_actions": ["edit", "applications"],
    }


def test_initial_history_fault_rolls_back_draft(management):
    client, path, _ = management
    headers = register(client)
    with write_transaction(path) as transaction:
        transaction.connection.execute(
            """CREATE TRIGGER reject_initial BEFORE INSERT ON internship_status_history
               BEGIN SELECT RAISE(ABORT, 'synthetic history failure'); END"""
        )
        transaction.commit()
    response = client.post(URL, headers=headers, json=FULL)
    assert response.status_code == 500
    assert response.json()["code"] == "INTERNAL_ERROR"
    assert stored(path) == ([], [])


def test_concurrent_patches_merge_independent_fields(management):
    client, path, _ = management
    headers = register(client)
    draft = create(client, headers, FULL)
    detail = f"{URL}/{draft['internship_id']}"
    with ThreadPoolExecutor(max_workers=2) as pool:
        first = pool.submit(client.patch, detail, headers=headers, json={"title": "New title"})
        second = pool.submit(client.patch, detail, headers=headers, json={"places": 3})
        assert first.result(timeout=10).status_code == second.result(timeout=10).status_code == 200
    assert client.get(detail, headers=headers).json() == draft | {"title": "New title", "places": 3}
    assert len(stored(path)[1]) == 1


def test_draft_title_preserves_ascii_apostrophe_in_response_and_storage(management):
    client, path, _ = management
    headers = register(client)
    title = "O\u0027Brien Internship"

    created = client.post(URL, headers=headers, json=FULL | {"title": title})
    assert created.status_code == 201
    draft = created.json()
    assert draft["status"] == "Draft"
    assert draft["title"] == title
    internship_id = draft["internship_id"]

    details = client.get(f"{URL}/{internship_id}", headers=headers)
    assert details.status_code == 200
    body = details.json()
    assert body["internship_id"] == internship_id
    assert body["status"] == "Draft"
    assert body["title"] == title

    with read_transaction(path) as connection:
        stored = connection.execute(
            "SELECT title FROM internship WHERE id = ?",
            (internship_id,),
        ).fetchone()
    assert stored is not None
    assert stored["title"] == title


def test_incomplete_draft_can_be_corrected_after_rejected_send(management):
    client, path, wall = management
    headers = register(client)
    fields = FULL | {"deadline": "2027-01-01"}
    draft = create(client, headers, fields)
    internship_id = draft["internship_id"]
    detail = f"{URL}/{internship_id}"
    commands = f"{detail}/commands"
    send = {"action": "send_for_review", "expected_status": "Draft"}
    assert draft["status"] == "Draft"
    assert {field: draft[field] for field in fields} == fields

    def snapshot():
        with read_transaction(path) as connection:
            row = connection.execute(
                "SELECT * FROM internship WHERE id = ?", (internship_id,)
            ).fetchone()
            assert row is not None
            history = connection.execute(
                "SELECT * FROM internship_status_history WHERE internship_id = ? ORDER BY id",
                (internship_id,),
            )
            return dict(row), [dict(event) for event in history]

    initial_row, initial_history = snapshot()
    assert initial_row["status"] == "Draft"
    assert initial_row["location"] == fields["location"]
    assert initial_row["review_revision"] == 0
    assert len(initial_history) == 1
    initial_event = initial_history[0]
    assert initial_event["previous_status"] is None
    assert initial_event["new_status"] == "Draft"
    assert initial_event["initiator_role"] == "Company Representative"

    wall[0] += timedelta(seconds=1)
    cleared = client.patch(detail, headers=headers, json={"location": None})
    assert cleared.status_code == 200
    before_send = client.get(detail, headers=headers)
    assert before_send.status_code == 200
    before_api = before_send.json()
    assert cleared.json() == before_api
    assert before_api["internship_id"] == internship_id
    assert before_api["status"] == "Draft"
    assert {field: before_api[field] for field in fields} == fields | {"location": None}
    before_row, before_history = snapshot()
    assert before_row == initial_row | {
        "location": None,
        "updated_at": wall[0].strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
    }
    assert before_history == initial_history

    wall[0] += timedelta(seconds=1)
    rejected = client.post(commands, headers=headers, json=send)
    assert rejected.status_code == 409
    error = rejected.json()
    assert error["code"] == "INCOMPLETE_DRAFT"
    assert [item["field"] for item in error["field_errors"]] == ["location"]
    after_rejection = client.get(detail, headers=headers)
    assert after_rejection.status_code == 200
    assert after_rejection.json() == before_api
    assert snapshot() == (before_row, before_history)

    wall[0] += timedelta(seconds=1)
    restored = client.patch(detail, headers=headers, json={"location": fields["location"]})
    assert restored.status_code == 200
    restored_api = restored.json()
    assert restored_api["internship_id"] == internship_id
    assert restored_api["status"] == "Draft"
    assert {field: restored_api[field] for field in fields} == fields
    restored_row, restored_history = snapshot()
    assert restored_row == before_row | {
        "location": fields["location"],
        "updated_at": wall[0].strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
    }
    assert restored_history == before_history

    wall[0] += timedelta(seconds=1)
    sent = client.post(commands, headers=headers, json=send)
    assert sent.status_code == 200
    pending = client.get(detail, headers=headers)
    assert pending.status_code == 200
    pending_api = pending.json()
    assert pending_api == sent.json()
    assert pending_api["internship_id"] == internship_id
    assert pending_api["status"] == "Pending Review"
    assert {field: pending_api[field] for field in fields} == fields
    pending_row, pending_history = snapshot()
    sent_at = wall[0].strftime("%Y-%m-%dT%H:%M:%S.%fZ")
    assert pending_row == restored_row | {
        "status": "Pending Review", "review_revision": 1, "updated_at": sent_at,
    }
    assert len(pending_history) == 2
    assert pending_history[:1] == initial_history
    transition = pending_history[1]
    assert transition["previous_status"] == "Draft"
    assert transition["new_status"] == "Pending Review"
    assert transition["initiator_role"] == "Company Representative"
    assert transition["changed_at"] == sent_at


@pytest.mark.parametrize("places", [-1, "2"], ids=["negative", "numeric-string"])
def test_places_rejects_remaining_strict_invalid_values(management, places):
    client, path, _ = management
    headers = register(client)
    draft = create(client, headers, FULL)
    detail = f"{URL}/{draft['internship_id']}"
    before = stored(path)
    for method, url in (("POST", URL), ("PATCH", detail)):
        response = client.request(method, url, headers=headers, json={"places": places})
        assert response.status_code == 422
        assert response.json()["code"] == "VALIDATION_ERROR"
        assert stored(path) == before


@pytest.mark.parametrize(("field", "value"), [("places", None), ("technology_stack", [])],
                         ids=["missing-places", "empty-stack"])
def test_incomplete_draft_send_rejects_missing_places_or_stack(management, field, value):
    client, path, wall = management
    headers = register(client)
    draft = create(client, headers, FULL)
    detail = f"{URL}/{draft['internship_id']}"
    _, initial_history = stored(path)

    cleared = client.patch(detail, headers=headers, json={field: value})
    assert cleared.status_code == 200
    assert cleared.json()["status"] == "Draft"
    assert {key: cleared.json()[key] for key in FULL} == FULL | {field: value}
    before = stored(path)
    assert before[1] == initial_history
    with read_transaction(path) as connection:
        assert connection.execute("SELECT review_revision FROM internship").fetchone()[0] == 0

    wall[0] += timedelta(seconds=1)
    rejected = client.post(
        f"{detail}/commands", headers=headers,
        json={"action": "send_for_review", "expected_status": "Draft"},
    )
    assert rejected.status_code == 409
    assert rejected.json()["code"] == "INCOMPLETE_DRAFT"
    assert [issue["field"] for issue in rejected.json()["field_errors"]] == [field]
    after = client.get(detail, headers=headers)
    assert after.status_code == 200 and after.json() == cleared.json()
    assert stored(path) == before


@pytest.mark.parametrize(
    ("deadline", "valid"),
    [("2028-02-29", True), ("2027-02-29", False)],
    ids=["leap-day-accepted", "non-leap-day-rejected"],
)
def test_calendar_leap_day_create_and_patch(management, deadline, valid):
    client, path, _ = management
    headers = register(client)
    draft = create(client, headers, FULL)
    before = stored(path)
    payload = {"deadline": deadline}
    response = client.post(URL, headers=headers, json=payload)
    if valid:
        assert response.status_code == 201
        assert response.json()["deadline"] == deadline
        created_url = f"{URL}/{response.json()['internship_id']}"
        assert client.get(created_url, headers=headers).json()["deadline"] == deadline
    else:
        assert response.status_code == 422
        assert response.json()["code"] == "VALIDATION_ERROR"
        assert stored(path) == before

    before_patch = stored(path)
    detail = f"{URL}/{draft['internship_id']}"
    response = client.patch(detail, headers=headers, json=payload)
    if valid:
        assert response.status_code == 200
        assert response.json()["deadline"] == deadline
        assert client.get(detail, headers=headers).json()["deadline"] == deadline
        with read_transaction(path) as connection:
            assert [row[0] for row in connection.execute(
                "SELECT deadline FROM internship ORDER BY id"
            )] == [deadline, deadline]
        assert stored(path)[1] == before_patch[1]
    else:
        assert response.status_code == 422
        assert response.json()["code"] == "VALIDATION_ERROR"
        assert stored(path) == before_patch
        assert client.get(detail, headers=headers).json()["deadline"] == FULL["deadline"]
