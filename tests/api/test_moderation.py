import json
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from pathlib import Path
from threading import Barrier

import pytest
from fastapi.testclient import TestClient
from test_application_status import transition_snapshot

from app.clock import Clock, format_utc
from app.config import AppConfig
from app.data.uow import read_transaction, write_transaction
from app.main import create_app
from app.services.auth import SignupService

COMPANY = "/api/v1/companies/me/internships"
MODERATION = "/api/v1/moderation/internships"
AUTH = "/api/v1/auth"
PASSWORD = "Synthetic Review Password"
ADMIN = "admin@example.org"
START = datetime(2026, 12, 4, tzinfo=UTC)
FULL = {
    "title": "Backend", "direction": "Software", "technology_stack": ["Python", "SQL"],
    "description": "Training", "responsibilities": "Build an API", "requirements": "Python",
    "places": 2, "location": "Kyiv", "work_format": "Remote", "duration": "4 weeks",
    "mentor_contact": "Synthetic mentor", "deadline": "2027-01-01",
}


@pytest.fixture
def review_app(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    wall = [START]
    monkeypatch.setattr("app.services.auth.monotonic", lambda: (wall[0] - START).total_seconds())
    clock = Clock(lambda: wall[0])
    path = tmp_path / "reviews.sqlite3"
    with TestClient(create_app(AppConfig(path), clock=clock)) as client:
        company = register(client, "company@example.org", "Company Representative")
        staff = SignupService(path, clock)
        staff.bootstrap(ADMIN, PASSWORD)
        moderator = moderator_headers(client, staff, "moderator@example.org")
        yield client, path, company, moderator, staff, wall


def register(client, email, role):
    payload = {"email": email, "password": PASSWORD, "role": role}
    if role == "Company Representative":
        payload["company_name"] = "Example Company"
    response = client.post(f"{AUTH}/signup", json=payload)
    assert response.status_code == 201
    return {"Authorization": f"Bearer {response.json()['token']}"}


def moderator_headers(client, staff, email):
    staff.provision_staff(ADMIN, PASSWORD, email, PASSWORD, "Moderator")
    response = client.post(f"{AUTH}/login", json={"email": email, "password": PASSWORD})
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json()['token']}"}


def create(client, headers, payload):
    response = client.post(COMPANY, headers=headers, json=payload)
    assert response.status_code == 201
    return response.json()["internship_id"]


def company_command(client, headers, identifier, action="send_for_review", expected="Draft"):
    return client.post(
        f"{COMPANY}/{identifier}/commands", headers=headers,
        json={"action": action, "expected_status": expected},
    )


def moderate(client, headers, identifier, revision, action="approve", **fields):
    return client.post(
        f"{MODERATION}/{identifier}/commands", headers=headers,
        json={"action": action, "review_revision": revision, **fields},
    )


def persisted(path, identifier):
    with read_transaction(path) as connection:
        row = dict(connection.execute("SELECT * FROM internship WHERE id = ?", (identifier,)).fetchone())
        history = [tuple(row) for row in connection.execute(
            """SELECT previous_status, new_status, changed_at, initiator_role
               FROM internship_status_history WHERE internship_id = ? ORDER BY id""",
            (identifier,),
        )]
        return row, history


def test_send_queue_rejection_and_resubmission(review_app):
    client, path, company, moderator, _, wall = review_app
    identifier = create(client, company, FULL)
    assert client.get(MODERATION, headers=moderator).json() == []
    assert client.get(f"{MODERATION}/{identifier}", headers=moderator).status_code == 404
    wall[0] += timedelta(seconds=1)
    send = company_command(client, company, identifier)
    assert send.status_code == 200
    assert send.json()["status"] == "Pending Review"
    assert "review_revision" not in send.json()
    view = {"internship_id": identifier, "company_name": "Example Company",
            "status": "Pending Review", "review_revision": 1, **FULL}
    assert client.get(MODERATION, headers=moderator).json() == [view]
    assert client.get(f"{MODERATION}/{identifier}", headers=moderator).json() == view
    assert client.get(MODERATION, headers=company).status_code == 403
    assert client.get(MODERATION).status_code == 401
    assert company_command(client, moderator, identifier).status_code == 403
    wall[0] += timedelta(seconds=1)
    result = moderate(client, moderator, identifier, 1, "reject", comment="  More detail  ")
    assert result.status_code == 200
    assert result.json() == {"internship_id": identifier, "action": "reject", "resulting_status": "Rejected"}
    rejected = persisted(path, identifier)
    assert rejected[0]["last_rejection_comment"] == "More detail"
    assert json.loads(rejected[0]["last_rejected_snapshot"]) == FULL
    assert rejected[0]["review_revision"] == 1
    assert client.get(MODERATION, headers=moderator).json() == []
    assert company_command(client, company, identifier, expected="Rejected").json()["code"] == "NO_CORRECTIONS"
    assert persisted(path, identifier) == rejected
    for fields in ({"title": " Changed "}, {"title": FULL["title"]}):
        assert client.patch(f"{COMPANY}/{identifier}", headers=company, json=fields).status_code == 200
    assert company_command(client, company, identifier, expected="Rejected").json()["code"] == "NO_CORRECTIONS"
    assert client.patch(f"{COMPANY}/{identifier}", headers=company, json={"places": 3}).status_code == 200
    assert company_command(client, company, identifier, expected="Rejected").status_code == 200
    pending = persisted(path, identifier)
    assert pending[0]["review_revision"] == 2
    assert pending[0]["last_rejected_snapshot"] == rejected[0]["last_rejected_snapshot"]
    stale = moderate(client, moderator, identifier, 1, "reject", comment="Must never replace")
    assert stale.status_code == 409
    assert stale.json() == {"code": "STALE_REVIEW", "message": "Дія недоступна"}
    assert persisted(path, identifier) == pending
    assert moderate(client, moderator, identifier, 3).status_code == 404
    assert persisted(path, identifier) == pending
    approved = moderate(client, moderator, identifier, 2)
    assert approved.status_code == 200
    assert approved.json() == {
        "internship_id": identifier, "action": "approve", "resulting_status": "Published",
    }
    row, history = persisted(path, identifier)
    assert row["review_revision"] == 2
    assert [(before, after) for before, after, _, _ in history] == [
        (None, "Draft"), ("Draft", "Pending Review"), ("Pending Review", "Rejected"),
        ("Rejected", "Pending Review"), ("Pending Review", "Published"),
    ]
    assert [role for _, _, _, role in history] == [
        "Company Representative", "Company Representative", "Moderator",
        "Company Representative", "Moderator",
    ]


def test_invalid_commands_and_unknown_cycles_leave_rows_unchanged(review_app):
    client, path, company, moderator, _, _ = review_app
    identifier = create(client, company, {})
    before = persisted(path, identifier)
    incomplete = company_command(client, company, identifier)
    assert incomplete.status_code == 409
    assert incomplete.json()["code"] == "INCOMPLETE_DRAFT"
    assert {item["field"] for item in incomplete.json()["field_errors"]} == set(FULL)
    assert company_command(client, company, identifier, "close", "Draft").json()["code"] == "STATE_CONFLICT"
    assert company_command(client, company, identifier, "close", "Published").json()["code"] == "STALE_STATE"
    unknown = moderate(client, moderator, identifier, 1)
    assert unknown.status_code == 404
    assert unknown.json() == moderate(client, moderator, identifier + 100, 1).json()
    for payload in (
        {"action": "approve"}, {"action": "approve", "review_revision": 1, "comment": None},
        {"action": "reject", "review_revision": 1, "comment": "x" * 501},
        *({"action": "approve", "review_revision": bad} for bad in [True, 1.0, "1", 0, -1, 2**63]),
    ):
        response = client.post(f"{MODERATION}/{identifier + 100}/commands", headers=moderator, json=payload)
        assert response.status_code == 422
    assert persisted(path, identifier) == before


@pytest.mark.parametrize("comment", [None, "  ", "x" * 500])
def test_reject_comment_boundary(review_app, comment):
    client, path, company, moderator, _, _ = review_app
    identifier = create(client, company, FULL)
    assert company_command(client, company, identifier).status_code == 200
    assert moderate(client, moderator, identifier, 1, "reject", comment=comment).status_code == 200
    result = client.get(f"{COMPANY}/{identifier}", headers=company).json()
    assert result["last_rejection_comment"] == ((comment or "").strip() or None)
    assert len(persisted(path, identifier)[1]) == 3


def test_two_moderators_same_revision_only_one_commits(review_app):
    client, path, company, moderator, staff, _ = review_app
    second = moderator_headers(client, staff, "second@example.org")
    identifier = create(client, company, FULL)
    assert company_command(client, company, identifier).status_code == 200
    for headers in (moderator, second):
        assert client.get(f"{MODERATION}/{identifier}", headers=headers).json()["review_revision"] == 1
    barrier = Barrier(2, timeout=10)

    def decide(headers, comment):
        barrier.wait()
        return moderate(client, headers, identifier, 1, "reject", comment=comment)

    with ThreadPoolExecutor(max_workers=2) as pool:
        one = pool.submit(decide, moderator, "First decision")
        two = pool.submit(decide, second, "Second decision")
        first_result, second_result = one.result(timeout=15), two.result(timeout=15)
    assert sorted([first_result.status_code, second_result.status_code]) == [200, 409]
    loser = second_result if first_result.status_code == 200 else first_result
    assert loser.json() == {"code": "STALE_REVIEW", "message": "Дія недоступна"}
    committed = persisted(path, identifier)
    row, history = committed
    assert row["last_rejection_comment"] == (
        "First decision" if first_result.status_code == 200 else "Second decision"
    )
    assert row["review_revision"] == 1
    assert json.loads(row["last_rejected_snapshot"]) == FULL
    assert len(history) == 3 and history[-1][:2] == ("Pending Review", "Rejected")
    assert moderate(client, moderator, identifier, 1).status_code == 409
    assert persisted(path, identifier) == committed


@pytest.mark.parametrize("stage", ["send", "reject", "close"])
def test_history_fault_rolls_back_whole_transition(review_app, stage):
    client, path, company, moderator, _, wall = review_app
    identifier = create(client, company, FULL)
    if stage != "send":
        assert company_command(client, company, identifier).status_code == 200
    if stage == "close":
        assert moderate(client, moderator, identifier, 1).status_code == 200
    before = persisted(path, identifier)
    wall[0] += timedelta(seconds=2)
    with write_transaction(path) as transaction:
        transaction.connection.execute(
            """CREATE TRIGGER reject_review_history BEFORE INSERT ON internship_status_history
               BEGIN SELECT RAISE(ABORT, 'synthetic transition failure'); END"""
        )
        transaction.commit()
    if stage == "reject":
        response = moderate(client, moderator, identifier, 1, "reject", comment="Never persists")
    elif stage == "close":
        response = company_command(client, company, identifier, "close", "Published")
    else:
        response = company_command(client, company, identifier)
    assert response.status_code == 500
    assert response.json()["code"] == "INTERNAL_ERROR"
    assert persisted(path, identifier) == before


def test_close_preserves_existing_applications_and_history(review_app):
    client, path, company, moderator, _, wall = review_app
    identifier = create(client, company, FULL)
    assert company_command(client, company, identifier).status_code == 200
    assert moderate(client, moderator, identifier, 1).status_code == 200
    register(client, "student@example.org", "Student")
    timestamp = format_utc(START)
    with write_transaction(path) as transaction:
        connection = transaction.connection
        student = connection.execute("SELECT student_id FROM student_profile").fetchone()[0]
        application = connection.execute(
            """INSERT INTO application(student_id, internship_id, status, submitted_at, created_at, updated_at)
               VALUES (?, ?, 'Submitted', ?, ?, ?) RETURNING id""",
            (student, identifier, timestamp, timestamp, timestamp),
        ).fetchone()[0]
        connection.execute(
            """INSERT INTO application_status_history
               (application_id, previous_status, new_status, changed_at, initiator_role)
               VALUES (?, NULL, 'Submitted', ?, 'Student')""", (application, timestamp),
        )
        transaction.commit()

    def applications():
        with read_transaction(path) as connection:
            return (
                [tuple(row) for row in connection.execute("SELECT * FROM application")],
                [tuple(row) for row in connection.execute("SELECT * FROM application_status_history")],
            )

    before = applications()
    response = company_command(client, company, identifier, "close", "Published")
    assert response.status_code == 200 and response.json()["status"] == "Closed"
    row, history = persisted(path, identifier)
    assert row["review_revision"] == 1
    assert history[-1][:2] == ("Published", "Closed")
    assert applications() == before
    assert company_command(client, company, identifier, "close", "Closed").status_code == 409
    assert applications() == before
    closed = transition_snapshot(path)
    assert closed[3][0]["status"] == "Closed"
    wall[0] += timedelta(seconds=1)

    rejected = company_command(client, company, identifier, "send_for_review", "Closed")

    assert rejected.status_code == 409
    assert rejected.json()["code"] == "STATE_CONFLICT"
    assert transition_snapshot(path) == closed


def test_inconsistent_revision_history_fails_closed(review_app):
    client, path, company, moderator, _, _ = review_app
    identifier = create(client, company, FULL)
    assert company_command(client, company, identifier).status_code == 200
    with write_transaction(path) as transaction:
        transaction.connection.execute("UPDATE internship SET review_revision = 2 WHERE id = ?", (identifier,))
        transaction.commit()
    before = persisted(path, identifier)
    assert moderate(client, moderator, identifier, 1).status_code == 500
    assert persisted(path, identifier) == before



def test_rejected_internship_normalized_patch_is_no_op(review_app):
    client, path, company, moderator, _, wall = review_app
    identifier = create(client, company, FULL)

    wall[0] += timedelta(seconds=1)
    assert company_command(client, company, identifier).status_code == 200

    wall[0] += timedelta(seconds=1)
    rejected = moderate(
        client,
        moderator,
        identifier,
        1,
        "reject",
        comment="More detail required",
    )
    assert rejected.status_code == 200

    before = persisted(path, identifier)
    assert before[0]["status"] == "Rejected"
    assert before[0]["review_revision"] == 1
    assert json.loads(before[0]["last_rejected_snapshot"]) == FULL

    url = f"{COMPANY}/{identifier}"
    current = client.get(url, headers=company)
    assert current.status_code == 200

    for _ in range(2):
        wall[0] += timedelta(seconds=1)

        response = client.patch(
            url,
            headers=company,
            json={
                "title": f"  {FULL['title']}  ",
                "technology_stack": [" Python ", "SQL", "Python"],
            },
        )

        assert response.status_code == 200
        assert response.json() == current.json()
        assert persisted(path, identifier) == before

    resubmit = company_command(
        client,
        company,
        identifier,
        expected="Rejected",
    )

    assert resubmit.status_code == 409
    assert resubmit.json()["code"] == "NO_CORRECTIONS"
    assert persisted(path, identifier) == before


def test_send_for_review_after_deadline_succeeds(review_app):
    client, path, company, moderator, _, wall = review_app
    fields = FULL | {"deadline": "2026-12-04"}
    identifier = create(client, company, fields)
    before_row, before_history = persisted(path, identifier)
    assert before_row["status"] == "Draft"
    assert before_row["review_revision"] == 0

    # 22:00 UTC is the next Kyiv midnight in December; sessions are still valid.
    wall[0] = START + timedelta(hours=22)
    response = company_command(client, company, identifier)
    assert response.status_code == 200
    assert response.json()["status"] == "Pending Review"
    assert {key: response.json()[key] for key in fields} == fields
    after_row, after_history = persisted(path, identifier)
    assert after_row == before_row | {
        "status": "Pending Review", "review_revision": 1,
        "updated_at": "2026-12-04T22:00:00.000000Z",
    }
    assert after_history == before_history + [(
        "Draft", "Pending Review", "2026-12-04T22:00:00.000000Z",
        "Company Representative",
    )]
    queue = client.get(MODERATION, headers=moderator)
    assert queue.status_code == 200
    assert [item["internship_id"] for item in queue.json()] == [identifier]


def test_allowed_actions_follow_internship_lifecycle(review_app):
    client, _, company, moderator, _, _ = review_app
    identifier = create(client, company, {})
    owner_url = f"{COMPANY}/{identifier}"
    review_url = f"{MODERATION}/{identifier}"

    def check_owner(checkpoint, status, expected_actions):
        response = client.get(owner_url, headers=company)
        assert response.status_code == 200, checkpoint
        body = response.json()
        assert body["status"] == status, checkpoint
        assert body["internship_id"] == identifier, checkpoint
        actions = body.get("allowed_actions")
        assert isinstance(actions, list), checkpoint
        assert all(isinstance(action, str) for action in actions), checkpoint
        assert len(actions) == len(set(actions)), checkpoint
        assert set(actions) == expected_actions, f"{checkpoint}: {actions!r}"

    check_owner("incomplete draft", "Draft", {"edit", "applications"})

    assert client.patch(owner_url, headers=company, json=FULL).status_code == 200
    check_owner("complete draft", "Draft", {"edit", "send_for_review", "applications"})

    assert company_command(client, company, identifier, expected="Draft").status_code == 200
    check_owner("first review", "Pending Review", {"applications"})
    first_review = client.get(review_url, headers=moderator)
    assert first_review.status_code == 200
    first_view = first_review.json()
    assert first_view["internship_id"] == identifier
    first_revision = first_view["review_revision"]
    assert type(first_revision) is int and first_revision == 1
    assert "allowed_actions" not in first_view
    forbidden = client.get(owner_url, headers=moderator)
    assert forbidden.status_code == 403
    assert forbidden.json()["code"] == "ROLE_FORBIDDEN"

    rejected = moderate(
        client, moderator, identifier, first_revision, "reject", comment="Add more places"
    )
    assert rejected.status_code == 200
    check_owner("rejected without corrections", "Rejected", {"edit", "applications"})

    assert client.patch(owner_url, headers=company, json={"places": 3}).status_code == 200
    check_owner("rejected with corrections", "Rejected", {"edit", "send_for_review", "applications"})

    assert company_command(client, company, identifier, expected="Rejected").status_code == 200
    check_owner("second review", "Pending Review", {"applications"})
    second_review = client.get(review_url, headers=moderator)
    assert second_review.status_code == 200
    second_revision = second_review.json()["review_revision"]
    assert type(second_revision) is int and second_revision == first_revision + 1

    assert moderate(client, moderator, identifier, second_revision).status_code == 200
    check_owner("published", "Published", {"close", "applications"})

    assert company_command(
        client, company, identifier, action="close", expected="Published"
    ).status_code == 200
    check_owner("closed", "Closed", {"applications"})


def test_stale_approve_preserves_current_pending_review(review_app):
    client, path, company, moderator, _, wall = review_app
    identifier = create(client, company, FULL)
    url = f"{MODERATION}/{identifier}"

    wall[0] += timedelta(seconds=1)
    response = company_command(client, company, identifier)
    assert response.status_code == 200
    assert response.json()["status"] == "Pending Review"

    first_review = client.get(url, headers=moderator)
    assert first_review.status_code == 200
    old_revision = first_review.json()["review_revision"]
    assert old_revision == 1

    wall[0] += timedelta(seconds=1)
    rejected = moderate(
        client,
        moderator,
        identifier,
        old_revision,
        "reject",
        comment="More detail required",
    )
    assert rejected.status_code == 200
    assert rejected.json()["resulting_status"] == "Rejected"

    wall[0] += timedelta(seconds=1)
    corrected = client.patch(
        f"{COMPANY}/{identifier}",
        headers=company,
        json={"places": 3},
    )
    assert corrected.status_code == 200

    resubmitted = company_command(
        client,
        company,
        identifier,
        expected="Rejected",
    )
    assert resubmitted.status_code == 200
    assert resubmitted.json()["status"] == "Pending Review"

    current_review = client.get(url, headers=moderator)
    assert current_review.status_code == 200
    current_view = current_review.json()
    current_revision = current_view["review_revision"]

    assert current_revision == old_revision + 1
    assert current_view["status"] == "Pending Review"
    assert current_view["places"] == 3

    before = persisted(path, identifier)
    assert before[0]["status"] == "Pending Review"
    assert before[0]["review_revision"] == current_revision
    assert len(before[1]) == 4

    wall[0] += timedelta(seconds=1)
    stale = moderate(
        client,
        moderator,
        identifier,
        old_revision,
        "approve",
    )

    assert stale.status_code == 409
    assert stale.json()["code"] == "STALE_REVIEW"

    assert persisted(path, identifier) == before

    unchanged = client.get(url, headers=moderator)
    assert unchanged.status_code == 200
    assert unchanged.json() == current_view

    wall[0] += timedelta(seconds=1)
    approved = moderate(
        client,
        moderator,
        identifier,
        current_revision,
        "approve",
    )
    assert approved.status_code == 200
    assert approved.json() == {
        "internship_id": identifier,
        "action": "approve",
        "resulting_status": "Published",
    }

    row, history = persisted(path, identifier)
    assert row["status"] == "Published"
    assert row["review_revision"] == current_revision
    assert history[:-1] == before[1]
    assert len(history) == len(before[1]) + 1
    assert history[-1][:2] == ("Pending Review", "Published")
    assert history[-1][3] == "Moderator"


def test_catalogue_visibility_follows_moderation_decisions(review_app):
    client, _, company, moderator, _, _ = review_app
    student = register(client, "catalogue-student@example.org", "Student")
    identifier = create(client, company, FULL)
    review = f"{MODERATION}/{identifier}"
    catalogue = "/api/v1/internships"

    assert company_command(client, company, identifier).status_code == 200
    first = client.get(review, headers=moderator)
    assert first.status_code == 200
    rejected = moderate(client, moderator, identifier, first.json()["review_revision"], "reject")
    assert rejected.status_code == 200
    assert rejected.json()["resulting_status"] == "Rejected"
    hidden = client.get(catalogue, headers=student)
    assert hidden.status_code == 200
    assert identifier not in [card["internship_id"] for card in hidden.json()]

    assert client.patch(f"{COMPANY}/{identifier}", headers=company, json={"places": 3}).status_code == 200
    assert company_command(client, company, identifier, expected="Rejected").status_code == 200
    second = client.get(review, headers=moderator)
    assert second.status_code == 200
    approved = moderate(client, moderator, identifier, second.json()["review_revision"])
    assert approved.status_code == 200
    assert approved.json()["resulting_status"] == "Published"
    visible = client.get(catalogue, headers=student)
    assert visible.status_code == 200
    assert [card["internship_id"] for card in visible.json()] == [identifier]


def test_stale_approve_error_does_not_disclose_private_state(review_app):
    client, _, company, moderator, _, _ = review_app
    identifier = create(client, company, FULL)
    review = f"{MODERATION}/{identifier}"

    assert company_command(client, company, identifier).status_code == 200
    previous = client.get(review, headers=moderator)
    assert previous.status_code == 200
    old_revision = previous.json()["review_revision"]
    assert moderate(client, moderator, identifier, old_revision, "reject").status_code == 200
    assert client.patch(f"{COMPANY}/{identifier}", headers=company, json={"places": 3}).status_code == 200
    assert company_command(client, company, identifier, expected="Rejected").status_code == 200
    current = client.get(review, headers=moderator)
    assert current.status_code == 200
    assert current.json()["status"] == "Pending Review"
    assert current.json()["review_revision"] == old_revision + 1

    stale = moderate(client, moderator, identifier, old_revision)
    assert stale.status_code == 409
    assert stale.json() == {"code": "STALE_REVIEW", "message": "Дія недоступна"}


@pytest.mark.parametrize(
    "stack",
    [["python", "SQL"], ["SQL", "Python"]],
    ids=["display-case", "list-order"],
)
def test_rejected_internship_stack_case_or_order_allows_resubmission(review_app, stack):
    client, path, company, moderator, _, wall = review_app
    assert FULL["technology_stack"] == ["Python", "SQL"]
    identifier = create(client, company, FULL)
    assert company_command(client, company, identifier).status_code == 200
    assert moderate(client, moderator, identifier, 1, "reject").status_code == 200
    rejected, history = persisted(path, identifier)
    assert rejected["status"] == "Rejected"
    assert rejected["review_revision"] == 1
    assert json.loads(rejected["last_rejected_snapshot"]) == FULL

    wall[0] += timedelta(seconds=1)
    url = f"{COMPANY}/{identifier}"
    patch = client.patch(url, headers=company, json={"technology_stack": stack})
    assert patch.status_code == 200
    assert patch.json()["technology_stack"] == stack
    edited, edited_history = persisted(path, identifier)
    assert edited | {"technology_stack": rejected["technology_stack"],
                     "updated_at": rejected["updated_at"]} == rejected
    assert json.loads(edited["technology_stack"]) == stack
    assert edited["updated_at"] == format_utc(wall[0])
    assert edited_history == history

    wall[0] += timedelta(seconds=1)
    sent = company_command(client, company, identifier, expected="Rejected")
    assert sent.status_code == 200
    assert sent.json()["status"] == "Pending Review"
    after, after_history = persisted(path, identifier)
    assert after == edited | {
        "status": "Pending Review",
        "review_revision": 2,
        "updated_at": format_utc(wall[0]),
    }
    assert after_history == history + [
        ("Rejected", "Pending Review", format_utc(wall[0]), "Company Representative"),
    ]
