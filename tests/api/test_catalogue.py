from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.clock import Clock, format_utc
from app.config import AppConfig
from app.data.uow import read_transaction, write_transaction
from app.main import create_app
from app.services.auth import SignupService

CATALOGUE = "/api/v1/internships"
MANAGEMENT = "/api/v1/companies/me/internships"
AUTH = "/api/v1/auth"
PASSWORD = "Synthetic Catalogue Password"
START = datetime(2026, 6, 30, 20, 59, 59, 999999, tzinfo=UTC)
FIELDS = {
    "title": "Backend", "direction": "Software", "technology_stack": ["Python", "SQL"],
    "description": "Training", "responsibilities": "Build an API", "requirements": "Python",
    "places": 2, "location": "Kyiv", "work_format": "Remote", "duration": "4 weeks",
    "mentor_contact": "Synthetic mentor", "deadline": "2026-06-30",
}
CARD_KEYS = {
    "internship_id", "company_id", "company_name", "status", "deadline_expired",
    "title", "technology_stack", "location", "work_format", "deadline",
}
DETAIL_KEYS = CARD_KEYS | (set(FIELDS) - CARD_KEYS)


@pytest.fixture
def catalogue_app(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    wall = [START]
    monkeypatch.setattr("app.services.auth.monotonic", lambda: (wall[0] - START).total_seconds())
    clock = Clock(lambda: wall[0])
    path = tmp_path / "catalogue.sqlite3"
    with TestClient(create_app(AppConfig(path), clock=clock)) as client:
        company = register(client, "company@example.org", "Company Representative")
        student = register(client, "student@example.org", "Student")
        yield client, path, company, student, wall, clock


def register(client, email, role):
    payload = {"email": email, "password": PASSWORD, "role": role}
    if role == "Company Representative":
        payload["company_name"] = "Example Company"
    response = client.post(f"{AUTH}/signup", json=payload)
    assert response.status_code == 201
    return {"Authorization": f"Bearer {response.json()['token']}"}


def moderator_headers(client, path, clock):
    staff = SignupService(path, clock)
    staff.bootstrap("admin@example.org", PASSWORD)
    staff.provision_staff(
        "admin@example.org", PASSWORD, "moderator@example.org", PASSWORD, "Moderator"
    )
    response = client.post(
        f"{AUTH}/login", json={"email": "moderator@example.org", "password": PASSWORD}
    )
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json()['token']}"}


def fixture_internship(client, path, company, status="Published", **fields):
    response = client.post(MANAGEMENT, headers=company, json=FIELDS | fields)
    assert response.status_code == 201
    identifier = response.json()["internship_id"]
    with write_transaction(path) as transaction:
        transaction.connection.execute(
            "UPDATE internship SET status = ? WHERE id = ?", (status, identifier)
        )
        transaction.commit()
    return identifier


def fixture_application(path, email, internship_id, status):
    timestamp = format_utc(START)
    with write_transaction(path) as transaction:
        connection = transaction.connection
        student = connection.execute("SELECT id FROM user_account WHERE email = ?", (email,)).fetchone()[0]
        connection.execute(
            """INSERT INTO application (student_id, internship_id, status, submitted_at, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (student, internship_id, status, None if status == "Draft" else timestamp, timestamp, timestamp),
        )
        transaction.commit()


def detail(client, headers, identifier):
    return client.get(f"{CATALOGUE}/{identifier}", headers=headers)


def test_catalogue_status_projection_role_and_order(catalogue_app):
    client, path, company, student, _, clock = catalogue_app
    moderator = moderator_headers(client, path, clock)
    assert client.get(CATALOGUE, headers=student).json() == []
    expired = fixture_internship(client, path, company, deadline="2026-06-29")
    hidden = [fixture_internship(client, path, company, status) for status in (
        "Draft", "Pending Review", "Rejected",
    )]
    closed = fixture_internship(client, path, company, "Closed")
    published = fixture_internship(client, path, company)
    for headers in (student, company, moderator):
        response = client.get(CATALOGUE, headers=headers)
        assert response.status_code == 200
        assert response.headers["cache-control"] == "no-store"
        cards = response.json()
        assert [card["internship_id"] for card in cards] == [expired, published]
        assert [card["deadline_expired"] for card in cards] == [True, False]
        assert all(set(card) == CARD_KEYS and card["status"] == "Published" for card in cards)
        assert all(detail(client, headers, identifier).status_code == 404 for identifier in hidden)
        for identifier in (published, closed):
            representation = detail(client, headers, identifier)
            assert representation.status_code == 200
            expected = DETAIL_KEYS | {"can_apply", "apply_block_reason"} if headers == student else DETAIL_KEYS
            assert set(representation.json()) == expected

    for headers in (company, moderator):
        for key in ("q", "company_id", "direction", "technology", "work_format"):
            assert client.get(f"{CATALOGUE}?{key}=&unknown=1", headers=headers).status_code == 403
        assert client.get(f"{CATALOGUE}?unknown=1", headers=headers).status_code == 422
    assert client.get(CATALOGUE).status_code == 401
    assert client.get(f"{CATALOGUE}/{published}").status_code == 401
    assert client.get(f"{CATALOGUE}/0", headers=student).status_code == 422
    assert client.get(f"{CATALOGUE}/{published}?role=Moderator", headers=student).status_code == 422


def test_deadline_is_inclusive_until_kyiv_midnight(catalogue_app):
    client, path, company, student, wall, _ = catalogue_app
    identifier = fixture_internship(client, path, company)
    before = detail(client, student, identifier).json()
    assert before["deadline_expired"] is False
    assert before["can_apply"] is True and before["apply_block_reason"] is None
    wall[0] += timedelta(microseconds=1)
    after = detail(client, student, identifier).json()
    assert after["deadline_expired"] is True
    assert after["can_apply"] is False and after["apply_block_reason"] == "DEADLINE_EXPIRED"
    assert client.get(CATALOGUE, headers=student).json()[0]["deadline_expired"] is True


def test_apply_reason_precedence_with_persisted_applications(catalogue_app):
    client, path, company, student, _, _ = catalogue_app
    other = register(client, "other@example.org", "Student")
    cases = [
        ("Closed", "2026-06-29", "Accepted", "CLOSED"),
        ("Published", "2026-06-29", "Accepted", "DEADLINE_EXPIRED"),
        ("Published", "2026-06-30", "Accepted", "ALREADY_ACCEPTED"),
        *[("Published", "2026-06-30", value, "ACTIVE_APPLICATION")
          for value in ("Draft", "Submitted", "Under Review", "Interview")],
        *[("Published", "2026-06-30", value, None) for value in ("Rejected", "Withdrawn")],
    ]
    for status, deadline, application, expected in cases:
        identifier = fixture_internship(client, path, company, status, deadline=deadline)
        fixture_application(path, "student@example.org", identifier, application)
        response = detail(client, student, identifier)
        assert response.status_code == 200
        assert response.json()["apply_block_reason"] == expected
        assert response.json()["can_apply"] is (expected is None)

    free = fixture_internship(client, path, company)
    fixture_application(path, "other@example.org", free, "Accepted")
    assert detail(client, student, free).json()["can_apply"] is True
    assert detail(client, other, free).json()["apply_block_reason"] == "ALREADY_ACCEPTED"


def test_close_removes_catalogue_card_but_keeps_direct_details(catalogue_app):
    client, path, company, student, _, _ = catalogue_app
    identifier = fixture_internship(client, path, company)
    fixture_application(path, "student@example.org", identifier, "Draft")
    assert detail(client, student, identifier).json()["apply_block_reason"] == "ACTIVE_APPLICATION"
    closed = client.post(
        f"{MANAGEMENT}/{identifier}/commands", headers=company,
        json={"action": "close", "expected_status": "Published"},
    )
    assert closed.status_code == 200
    assert client.get(CATALOGUE, headers=student).json() == []
    assert detail(client, student, identifier).json()["apply_block_reason"] == "CLOSED"
    with read_transaction(path) as connection:
        assert connection.execute("SELECT status FROM application").fetchone()[0] == "Draft"


def test_search_uses_unicode_substrings_only_in_contract_fields(catalogue_app):
    client, path, company, student, _, _ = catalogue_app
    title = fixture_internship(client, path, company, title="Straße")
    description = fixture_internship(client, path, company, description="Die Straße entlang")
    requirements = fixture_internship(client, path, company, requirements="Read: Straße")
    fixture_internship(client, path, company, responsibilities="Straße")
    fixture_internship(client, path, company, "Closed", title="Straße")
    response = client.get(CATALOGUE, headers=student, params={"q": "  STRASSE  "})
    assert response.status_code == 200
    assert [card["internship_id"] for card in response.json()] == [title, description, requirements]
    assert client.get(CATALOGUE, headers=student, params={"q": "unmatched"}).json() == []
    assert client.get(CATALOGUE, headers=student, params={"q": " "}).json() == (
        client.get(CATALOGUE, headers=student).json()
    )


def test_all_filters_intersect_and_reset_keeps_catalogue_order(catalogue_app):
    client, path, company, student, _, _ = catalogue_app
    other = register(client, "other-company@example.org", "Company Representative")
    fields = {"direction": "Straße", "title": "Target practice", "technology_stack": ["C#"]}
    selected = fixture_internship(client, path, company, **fields, deadline="2026-06-29")
    fixture_internship(client, path, other, **fields)
    fixture_internship(client, path, company, **(fields | {"direction": "Straße Extra"}))
    fixture_internship(client, path, company, **(fields | {"technology_stack": ["C"]}))
    fixture_internship(client, path, company, **(fields | {"technology_stack": ["C# tooling"]}))
    fixture_internship(client, path, company, **(fields | {"title": "Unrelated"}))
    fixture_internship(client, path, company, **fields, work_format="Office")
    absent_format = fixture_internship(client, path, company, **fields, work_format=None)
    fixture_internship(client, path, company, "Closed", **fields)

    params = {
        "q": "target", "company_id": "1", "direction": " STRASSE ",
        "technology": " c# ", "work_format": "Remote",
    }
    response = client.get(CATALOGUE, headers=student, params=params)
    assert response.status_code == 200
    assert [card["internship_id"] for card in response.json()] == [selected]
    assert response.json()[0]["deadline_expired"] is True
    params.pop("work_format")
    assert absent_format in [
        card["internship_id"] for card in client.get(CATALOGUE, headers=student, params=params).json()
    ]
    assert client.get(CATALOGUE, headers=student, params={"company_id": "999"}).json() == []
    reset = client.get(CATALOGUE, headers=student).json()
    ids = [card["internship_id"] for card in reset]
    assert len(ids) == 8 and ids == sorted(ids) and absent_format in ids


def test_catalogue_rejects_invalid_and_repeated_query_parameters(catalogue_app):
    client, _, _, student, _, _ = catalogue_app
    invalid = [
        {"unknown": "1"}, {"company_id": ""}, {"company_id": "0"}, {"company_id": "1.0"},
        {"company_id": "9223372036854775808"}, {"work_format": "remote"},
        {"work_format": "Remote "}, {"direction": " "}, {"technology": ""},
        {"q": "я" * 2001}, {"direction": "я" * 151}, {"technology": "я" * 101},
        [("q", "x"), ("q", "x")], [("company_id", "1"), ("company_id", "2")],
    ]
    for params in invalid:
        response = client.get(CATALOGUE, headers=student, params=params)
        assert response.status_code == 422, params
        assert response.json()["code"] == "VALIDATION_ERROR"
        assert response.headers["cache-control"] == "no-store"
    assert client.get(CATALOGUE, headers=student, params={"company_id": str(2**63 - 1)}).json() == []


def test_direction_filter_alone_matches_only_normalized_exact_value(catalogue_app):
    client, path, company, student, _, _ = catalogue_app
    exact_id = fixture_internship(
        client, path, company, direction="Straße Engineering",
    )
    longer_id = fixture_internship(
        client, path, company, direction="Straße Engineering Platform",
    )

    unfiltered = client.get(CATALOGUE, headers=student)
    assert unfiltered.status_code == 200
    assert sorted(card["internship_id"] for card in unfiltered.json()) == sorted(
        [exact_id, longer_id]
    )

    filtered = client.get(
        CATALOGUE,
        headers=student,
        params={"direction": "  STRASSE ENGINEERING  "},
    )

    assert filtered.status_code == 200
    assert [card["internship_id"] for card in filtered.json()] == [exact_id]
