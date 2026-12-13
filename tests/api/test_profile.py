from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.clock import Clock
from app.config import AppConfig
from app.data.uow import read_transaction, write_transaction
from app.main import create_app
from app.services.auth import SignupService

PROFILE = "/api/v1/students/me/profile"
AUTH = "/api/v1/auth"
PASSWORD = "Synthetic Profile Password"
START = datetime(2026, 12, 4, tzinfo=UTC)
FULL = {
    "full_name": "Test Student",
    "academic_group": "SE-01",
    "contact_email": "Contact@example.org",
    "phone_number": "+380 (12) 345-6789",
    "skills": ["Python"],
    "interests": ["Backend"],
}


@pytest.fixture
def profile_app(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    wall = [START]
    monkeypatch.setattr("app.services.auth.monotonic", lambda: (wall[0] - START).total_seconds())
    clock = Clock(lambda: wall[0])
    path = tmp_path / "profile.sqlite3"
    with TestClient(create_app(AppConfig(path), clock=clock)) as client:
        yield client, path, wall, clock


def register(client, email="student@example.org", role="Student"):
    payload = {"email": email, "password": PASSWORD, "role": role}
    if role == "Company Representative":
        payload["company_name"] = "Example Company"
    response = client.post(f"{AUTH}/signup", json=payload)
    assert response.status_code == 201
    return {"Authorization": f"Bearer {response.json()['token']}"}


def persisted(path):
    with read_transaction(path) as connection:
        return tuple(connection.execute("SELECT * FROM student_profile").fetchone())


def test_initial_profile_patch_omission_and_clear(profile_app):
    client, _, _, _ = profile_app
    headers = register(client)
    initial = client.get(PROFILE, headers=headers)
    assert initial.status_code == 200
    assert initial.headers["cache-control"] == "no-store"
    assert initial.json() == dict.fromkeys(FULL) | {"skills": [], "interests": []}
    incomplete = client.patch(PROFILE, json={"phone_number": None}, headers=headers)
    assert incomplete.status_code == 422
    assert incomplete.json()["code"] == "PROFILE_INCOMPLETE"
    saved = client.patch(
        PROFILE, json={**FULL, "full_name": " Test Student ", "skills": ["Python", " python "]},
        headers=headers,
    )
    assert saved.status_code == 200
    assert saved.json() == FULL
    for update in ({"academic_group": "SE-02"}, {"contact_email": None}, {"phone_number": None},
                   {"skills": []}):
        response = client.patch(PROFILE, json=update, headers=headers)
        assert response.status_code == 200
        if "academic_group" in update:
            assert response.json() == FULL | update
    assert client.get(PROFILE, headers=headers).json() == FULL | {
        "academic_group": "SE-02", "contact_email": None, "phone_number": None, "skills": [],
    }


@pytest.mark.parametrize("invalid", [
    {}, {"full_name": None}, {"academic_group": None}, {"skills": None}, {"interests": None},
    {"unknown": 1}, {"student_id": 2}, {"updated_at": "now"}, {"full_name": 1},
    {"full_name": "x" * 151}, {"academic_group": "x" * 51}, {"academic_group": " "},
    {"contact_email": "invalid"}, {"contact_email": "x" * 255},
    {"phone_number": "123456"}, {"phone_number": "1" * 16}, {"phone_number": "12+345678"},
    {"phone_number": "(" * 26 + "1234567"}, {"phone_number": "１２３４５６７"},
    {"skills": ["x"] * 51}, {"interests": ["x" * 101]}, {"skills": [1]}, {"interests": [" "]},
])
def test_invalid_patch_is_atomic(profile_app, invalid):
    client, path, _, _ = profile_app
    headers = register(client)
    assert client.patch(PROFILE, headers=headers, json=FULL).status_code == 200
    before = persisted(path)
    body = {"full_name": "Do not persist", **invalid} if invalid else {}
    response = client.patch(PROFILE, headers=headers, json=body)
    assert response.status_code == 422
    assert response.json()["code"] == "VALIDATION_ERROR"
    assert persisted(path) == before


def test_boundaries_and_normalized_noop(profile_app):
    client, path, wall, _ = profile_app
    headers = register(client)
    body = FULL | {
        "full_name": "x" * 150, "academic_group": "y" * 50,
        "skills": [str(i) for i in range(50)], "interests": ["z" * 100],
        "phone_number": "1" * 15,
    }
    assert client.patch(PROFILE, headers=headers, json=body).status_code == 200
    before = persisted(path)
    wall[0] += timedelta(seconds=10)
    assert client.patch(
        PROFILE, headers=headers, json={"full_name": f" {body['full_name']} "}
    ).status_code == 200
    assert persisted(path) == before
    for patch, expected in (({"phone_number": "1234567"}, "1234567"), ({"phone_number": " "}, None)):
        response = client.patch(PROFILE, headers=headers, json=patch)
        assert response.status_code == 200
        assert response.json()["phone_number"] == expected


def test_authentication_and_role_isolation(profile_app):
    client, path, wall, clock = profile_app
    student = register(client)
    second = register(client, "other@example.org")
    company = register(client, "company@example.org", "Company Representative")
    service = SignupService(path, clock)
    service.bootstrap("admin@example.org", PASSWORD)
    service.provision_staff("admin@example.org", PASSWORD, "mod@example.org", PASSWORD, "Moderator")
    login = client.post(f"{AUTH}/login", json={"email": "mod@example.org", "password": PASSWORD})
    assert login.status_code == 200
    moderator = {"Authorization": f"Bearer {login.json()['token']}"}
    for headers in ({}, {"Authorization": "Bearer invalid"}, {"Authorization": "Bearer " + "A" * 43}):
        response = client.get(PROFILE, headers=headers)
        assert response.status_code == 401
        assert response.headers["www-authenticate"] == "Bearer"
    for headers in (company, moderator):
        assert client.get(PROFILE, headers=headers).status_code == 403
        assert client.patch(PROFILE, headers=headers, json=FULL).status_code == 403
    assert client.patch(PROFILE, headers=student, json=FULL).status_code == 200
    assert client.get(f"{PROFILE}?student_id=1", headers=second).status_code == 422
    assert client.get(PROFILE, headers=second).json()["full_name"] is None
    assert client.post(f"{AUTH}/logout", headers=student).status_code == 204
    assert client.get(PROFILE, headers=student).status_code == 401
    wall[0] += timedelta(hours=24)
    assert client.patch(PROFILE, headers=second, json=FULL).status_code == 401


def test_missing_profile_is_internal_error(profile_app):
    client, path, _, _ = profile_app
    headers = register(client)
    with write_transaction(path) as transaction:
        transaction.connection.execute("DELETE FROM student_profile")
        transaction.commit()
    for response in (client.get(PROFILE, headers=headers),
                     client.patch(PROFILE, headers=headers, json=FULL)):
        assert response.status_code == 500
        assert response.json()["code"] == "INTERNAL_ERROR"


def test_write_failure_rolls_back(profile_app):
    client, path, _, _ = profile_app
    headers = register(client)
    before = persisted(path)
    with write_transaction(path) as transaction:
        transaction.connection.execute(
            """CREATE TRIGGER reject_update AFTER UPDATE ON student_profile
               BEGIN SELECT RAISE(FAIL, 'synthetic write failure'); END"""
        )
        transaction.commit()
    response = client.patch(PROFILE, headers=headers, json=FULL)
    assert response.status_code == 500
    assert response.json()["code"] == "INTERNAL_ERROR"
    assert persisted(path) == before


def test_concurrent_patches_merge_independent_fields(profile_app):
    client, _, _, _ = profile_app
    headers = register(client)
    assert client.patch(PROFILE, headers=headers, json=FULL).status_code == 200
    with ThreadPoolExecutor(max_workers=2) as pool:
        first = pool.submit(client.patch, PROFILE, headers=headers, json={"skills": ["SQLite"]})
        second = pool.submit(client.patch, PROFILE, headers=headers, json={"interests": ["Testing"]})
        assert first.result(timeout=10).status_code == second.result(timeout=10).status_code == 200
    assert client.get(PROFILE, headers=headers).json() == FULL | {
        "skills": ["SQLite"], "interests": ["Testing"]
    }


def test_rejected_phone_only_patch_preserves_initial_profile(profile_app):
    client, path, wall, _ = profile_app
    headers = register(client)

    before = client.get(PROFILE, headers=headers)
    assert before.status_code == 200
    initial_profile = before.json()
    assert initial_profile["full_name"] is None
    assert initial_profile["academic_group"] is None
    assert initial_profile["phone_number"] is None

    profile_rows = "SELECT * FROM student_profile ORDER BY student_id"
    with read_transaction(path) as connection:
        before_rows = [dict(row) for row in connection.execute(profile_rows)]
    assert len(before_rows) == 1

    wall[0] += timedelta(seconds=1)
    rejected = client.patch(
        PROFILE,
        headers=headers,
        json={"phone_number": "+380501234567"},
    )

    assert rejected.status_code == 422
    assert rejected.json()["code"] == "PROFILE_INCOMPLETE"

    after = client.get(PROFILE, headers=headers)
    assert after.status_code == 200
    assert after.json() == initial_profile

    with read_transaction(path) as connection:
        after_rows = [dict(row) for row in connection.execute(profile_rows)]
    assert after_rows == before_rows


def test_profile_lists_keep_first_seen_values_and_order(profile_app):
    client, _, _, _ = profile_app
    headers = register(client)
    values = {
        "skills": [" SQLite ", "Straße", "sqlite", " Python ", "STRASSE"],
        "interests": [" Testing ", "Backend", "testing", " APIs ", "BACKEND"],
    }
    expected = FULL | {
        "skills": ["SQLite", "Straße", "Python"],
        "interests": ["Testing", "Backend", "APIs"],
    }
    updated = client.patch(PROFILE, headers=headers, json=FULL | values)
    assert updated.status_code == 200
    assert updated.json() == expected
    reread = client.get(PROFILE, headers=headers)
    assert reread.status_code == 200
    assert reread.json() == expected
