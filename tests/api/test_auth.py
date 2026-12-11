import re
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from hashlib import sha256
from pathlib import Path
from threading import Barrier

import pytest
from argon2 import PasswordHasher, Type, extract_parameters
from fastapi.testclient import TestClient

from app.clock import Clock
from app.config import AppConfig
from app.data.uow import WriteTransaction, read_transaction, write_transaction
from app.main import create_app
from app.services import auth

SIGNUP = "/api/v1/auth/signup"
PASSWORD = " SyntheticPass!123 "
STUDENT = {"email": "student@example.org", "password": PASSWORD, "role": "Student"}
COMPANY = {
    "email": "representative@example.org",
    "password": PASSWORD,
    "role": "Company Representative",
    "company_name": "  Synthetic Company  ",
}


@pytest.fixture
def signup_app(tmp_path: Path):
    path = tmp_path / "signup.sqlite3"
    with TestClient(create_app(AppConfig(path))) as client:
        yield client, path


def row_counts(path: Path) -> tuple[int, int, int, int]:
    with read_transaction(path) as connection:
        row = connection.execute(
            """SELECT (SELECT count(*) FROM user_account),
                      (SELECT count(*) FROM student_profile),
                      (SELECT count(*) FROM company),
                      (SELECT count(*) FROM session)"""
        ).fetchone()
        return tuple(row)


def test_student_signup_stores_only_hash_and_digest(signup_app) -> None:
    client, path = signup_app
    response = client.post(SIGNUP, json={**STUDENT, "email": "  STUDENT@EXAMPLE.ORG  "})
    assert response.status_code == 201
    assert response.headers["cache-control"] == "no-store"
    result = response.json()
    assert set(result) == {"token", "expires_at", "role"}
    assert result["role"] == "Student"
    assert re.fullmatch(r"[A-Za-z0-9_-]{43}", result["token"])
    assert re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{6}Z", result["expires_at"])
    assert row_counts(path) == (1, 1, 0, 1)

    with read_transaction(path) as connection:
        account = connection.execute("SELECT * FROM user_account").fetchone()
        profile = connection.execute("SELECT * FROM student_profile").fetchone()
        session = connection.execute("SELECT * FROM session").fetchone()
        assert account["email"] == "student@example.org"
        assert profile["student_id"] == session["user_id"] == account["id"]
        assert tuple(profile[key] for key in ("full_name", "academic_group", "contact_email", "phone_number")) == (
            None, None, None, None
        )
        assert (profile["skills"], profile["interests"]) == ("[]", "[]")
        encoded = account["password_hash"]
        parameters = extract_parameters(encoded)
        assert parameters.type is Type.ID
        assert (parameters.memory_cost, parameters.time_cost, parameters.parallelism) == (65_536, 3, 1)
        assert (parameters.salt_len, parameters.hash_len) == (16, 32)
        assert PasswordHasher().verify(encoded, PASSWORD)
        assert session["token_hash"] == sha256(result["token"].encode("ascii")).digest()
        assert session["created_at"] == account["created_at"] == profile["created_at"]
        assert session["expires_at"] == result["expires_at"]
        assert datetime.fromisoformat(session["expires_at"]) - datetime.fromisoformat(
            session["created_at"]
        ) == timedelta(hours=24)
        assert session["revoked_at"] is None


def test_company_signup_links_owner_and_allows_equal_company_names(signup_app) -> None:
    client, path = signup_app
    first = client.post(SIGNUP, json=COMPANY)
    second = client.post(SIGNUP, json={**COMPANY, "email": "other@example.org"})
    assert first.status_code == second.status_code == 201
    assert first.json()["role"] == second.json()["role"] == "Company Representative"
    assert set(first.json()) == set(second.json()) == {"role", "token", "expires_at"}
    assert row_counts(path) == (2, 0, 2, 2)
    with read_transaction(path) as connection:
        rows = connection.execute(
            """SELECT company.name, user_account.email, user_account.role
               FROM company JOIN user_account ON user_account.id = company.representative_id
               JOIN session ON session.user_id = user_account.id ORDER BY company.id"""
        )
        assert [tuple(row) for row in rows] == [
            ("Synthetic Company", "representative@example.org", "Company Representative"),
            ("Synthetic Company", "other@example.org", "Company Representative"),
        ]


def test_duplicate_is_global_across_roles_after_normalization(signup_app) -> None:
    client, path = signup_app
    assert client.post(SIGNUP, json=STUDENT).status_code == 201
    result = client.post(SIGNUP, json={**COMPANY, "email": " STUDENT@EXAMPLE.ORG "})
    assert result.status_code == 409
    assert result.json() == {"code": "EMAIL_CONFLICT", "message": "Не вдалося зареєструватися"}
    assert result.headers["cache-control"] == "no-store"
    assert row_counts(path) == (1, 1, 0, 1)


@pytest.mark.parametrize("role", ["Moderator", "System Administrator"])
def test_public_signup_rejects_staff(signup_app, role: str) -> None:
    client, path = signup_app
    response = client.post(SIGNUP, json={**STUDENT, "role": role})
    assert response.status_code == 422
    assert response.json()["code"] == "VALIDATION_ERROR"
    assert row_counts(path) == (0, 0, 0, 0)


@pytest.mark.parametrize("length, expected", [(14, 422), (15, 201), (128, 201), (129, 422)])
def test_password_limits_are_unicode_code_points(signup_app, length: int, expected: int) -> None:
    client, path = signup_app
    response = client.post(SIGNUP, json={**STUDENT, "password": "я" * length})
    assert response.status_code == expected
    assert row_counts(path) == ((1, 1, 0, 1) if expected == 201 else (0, 0, 0, 0))


@pytest.mark.parametrize(
    "payload",
    [
        {**STUDENT, "email": "invalid-email"},
        {**STUDENT, "password": 123456789012345},
        {**STUDENT, "company_name": "Synthetic Company"},
        {**STUDENT, "role": "Company Representative"},
        {**COMPANY, "company_name": "   "},
        {**COMPANY, "company_name": "x" * 201},
        {**STUDENT, "unrecognized": "unexpected"},
    ],
)
def test_signup_rejects_invalid_fields_without_echoing_input(signup_app, payload) -> None:
    client, path = signup_app
    response = client.post(SIGNUP, json=payload)
    assert response.status_code == 422
    assert response.json() == {"code": "VALIDATION_ERROR", "message": "Некоректні вхідні дані"}
    assert PASSWORD not in response.text
    assert response.headers["cache-control"] == "no-store"
    assert row_counts(path) == (0, 0, 0, 0)


@pytest.mark.parametrize(
    "payload, trigger",
    [
        (STUDENT, """CREATE TRIGGER reject_profile BEFORE INSERT ON student_profile
                     BEGIN SELECT RAISE(ABORT, 'synthetic fault'); END"""),
        (COMPANY, """CREATE TRIGGER reject_company BEFORE INSERT ON company
                     BEGIN SELECT RAISE(ABORT, 'synthetic fault'); END"""),
        (STUDENT, """CREATE TRIGGER reject_session BEFORE INSERT ON session
                     BEGIN SELECT RAISE(ABORT, 'synthetic fault'); END"""),
        (COMPANY, """CREATE TRIGGER reject_session BEFORE INSERT ON session
                     BEGIN SELECT RAISE(ABORT, 'synthetic fault'); END"""),
    ],
)
def test_signup_rolls_back_if_dependent_write_fails(signup_app, payload, trigger: str) -> None:
    client, path = signup_app
    with write_transaction(path) as transaction:
        transaction.connection.execute(trigger)
        transaction.commit()
    response = client.post(SIGNUP, json=payload)
    assert response.status_code == 500
    assert response.json() == {"code": "INTERNAL_ERROR", "message": "Внутрішня помилка системи"}
    assert row_counts(path) == (0, 0, 0, 0)


def test_concurrent_signup_with_same_normalized_email(signup_app, monkeypatch) -> None:
    client, path = signup_app
    barrier = Barrier(2, timeout=10)
    original_hash = auth.hash_password

    def synchronized_hash(password: str) -> str:
        password_hash = original_hash(password)
        barrier.wait()
        return password_hash

    monkeypatch.setattr(auth, "hash_password", synchronized_hash)
    with ThreadPoolExecutor(max_workers=2) as pool:
        student = pool.submit(client.post, SIGNUP, json=STUDENT)
        company = pool.submit(client.post, SIGNUP, json={**COMPANY, "email": " STUDENT@EXAMPLE.ORG "})
        student_result, company_result = student.result(timeout=15), company.result(timeout=15)
    assert sorted([student_result.status_code, company_result.status_code]) == [201, 409]
    expected_role_counts = (1, 0) if student_result.status_code == 201 else (0, 1)
    assert row_counts(path) == (1, *expected_role_counts, 1)


def test_unknown_commit_returns_no_token_and_does_not_repeat(signup_app, monkeypatch) -> None:
    client, path = signup_app
    original_commit = WriteTransaction.commit
    calls = 0

    def report_failure_after_commit(transaction: WriteTransaction) -> None:
        nonlocal calls
        calls += 1
        original_commit(transaction)
        raise sqlite3.OperationalError("synthetic commit acknowledgement failure")

    monkeypatch.setattr(WriteTransaction, "commit", report_failure_after_commit)
    response = client.post(SIGNUP, json=STUDENT)
    assert response.status_code == 500
    assert response.json()["code"] == "COMMIT_OUTCOME_UNKNOWN"
    assert set(response.json()) == {"code", "message"}
    assert calls == 1
    assert row_counts(path) == (1, 1, 0, 1)


def test_signup_clock_failure_rolls_back(tmp_path: Path) -> None:
    path = tmp_path / "clock.sqlite3"
    readings = iter([datetime(2026, 12, 4, tzinfo=UTC), datetime(2026, 12, 4)])
    app = create_app(AppConfig(path), clock=Clock(lambda: next(readings)))
    with TestClient(app) as client:
        response = client.post(SIGNUP, json=STUDENT)
    assert response.status_code == 500
    assert response.json()["code"] == "CLOCK_UNSAFE"
    assert row_counts(path) == (0, 0, 0, 0)


def test_openapi_documents_both_public_signup_variants(signup_app) -> None:
    client, _ = signup_app
    operation = client.get("/openapi.json").json()["paths"][SIGNUP]["post"]
    assert operation["operationId"] == "signup"
    assert not operation.get("security")
    variants = operation["requestBody"]["content"]["application/json"]["schema"]["oneOf"]
    assert [variant["properties"]["role"]["const"] for variant in variants] == [
        "Student",
        "Company Representative",
    ]


@pytest.mark.parametrize(
    "body, media_type, status, code",
    [
        (b'{"role":"Student","role":"Student"}', "application/json", 400, "MALFORMED_JSON"),
        (b'{"email":NaN}', "application/json", 400, "MALFORMED_JSON"),
        (b"{", "application/json", 400, "MALFORMED_JSON"),
        (b"{}", "text/plain", 415, "UNSUPPORTED_MEDIA_TYPE"),
        (b"x" * (256 * 1024 + 1), "application/json", 413, "PAYLOAD_TOO_LARGE"),
    ],
)
def test_signup_transport_errors(signup_app, body, media_type, status, code) -> None:
    client, path = signup_app
    response = client.post(SIGNUP, content=body, headers={"content-type": media_type})
    assert response.status_code == status
    assert response.json()["code"] == code
    assert row_counts(path) == (0, 0, 0, 0)


LOGIN = "/api/v1/auth/login"
LOGOUT = "/api/v1/auth/logout"


def test_login_logout_and_independent_sessions(signup_app, caplog) -> None:
    client, path = signup_app
    initial = client.post(SIGNUP, json=STUDENT).json()
    login = client.post(LOGIN, json={"email": " STUDENT@EXAMPLE.ORG ", "password": PASSWORD})
    assert login.status_code == 200
    assert login.headers["cache-control"] == "no-store"
    result = login.json()
    assert set(result) == {"token", "expires_at", "role"}
    assert result["role"] == "Student"
    assert result["token"] != initial["token"]
    assert row_counts(path) == (1, 1, 0, 2)
    with read_transaction(path) as connection:
        row = connection.execute(
            "SELECT token_hash, created_at, expires_at FROM session ORDER BY id DESC LIMIT 1"
        ).fetchone()
        assert row["token_hash"] == sha256(result["token"].encode("ascii")).digest()
        assert row["expires_at"] == result["expires_at"]
        assert datetime.fromisoformat(row["expires_at"]) - datetime.fromisoformat(
            row["created_at"]
        ) == timedelta(hours=24)
    headers = {"Authorization": f"Bearer {result['token']}"}
    response = client.post(LOGOUT, headers=headers)
    assert response.status_code == 204
    assert response.content == b""
    assert "content-type" not in response.headers
    assert response.headers["cache-control"] == "no-store"
    repeated = client.post(LOGOUT, headers=headers)
    assert repeated.status_code == 401
    assert repeated.json()["code"] == "AUTH_REQUIRED"
    assert repeated.headers["www-authenticate"] == "Bearer"
    assert client.post(LOGOUT, headers={"Authorization": f"Bearer {initial['token']}"}).status_code == 204
    assert PASSWORD not in caplog.text
    assert result["token"] not in caplog.text


def test_login_unknown_and_wrong_password_are_indistinguishable(signup_app) -> None:
    client, path = signup_app
    assert client.post(SIGNUP, json=STUDENT).status_code == 201
    wrong = client.post(LOGIN, json={"email": STUDENT["email"], "password": "wrong"})
    unknown = client.post(LOGIN, json={"email": "unknown@example.org", "password": "wrong"})
    assert wrong.status_code == unknown.status_code == 401
    assert wrong.content == unknown.content
    assert wrong.json() == {"code": "INVALID_CREDENTIALS", "message": "Не вдалося увійти"}
    invalid = client.post(LOGIN, json={"email": STUDENT["email"], "password": ""})
    assert invalid.status_code == 422
    assert row_counts(path) == (1, 1, 0, 1)


@pytest.mark.parametrize("header", [None, "Basic YQ==", "Bearer invalid", "Bearer " + "A" * 43])
def test_logout_rejects_missing_invalid_and_unknown_bearer(signup_app, header) -> None:
    client, path = signup_app
    headers = {"Authorization": header} if header else {}
    response = client.post(LOGOUT, headers=headers)
    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"
    assert response.json()["code"] == "AUTH_REQUIRED"
    assert row_counts(path) == (0, 0, 0, 0)


def test_login_session_insert_failure_and_concurrent_logout(signup_app) -> None:
    client, path = signup_app
    token = client.post(SIGNUP, json=STUDENT).json()["token"]
    with write_transaction(path) as transaction:
        transaction.connection.execute(
            """CREATE TRIGGER reject_login_session BEFORE INSERT ON session
               BEGIN SELECT RAISE(ABORT, 'synthetic fault'); END"""
        )
        transaction.commit()
    failed = client.post(LOGIN, json={"email": STUDENT["email"], "password": PASSWORD})
    assert failed.status_code == 500
    assert failed.json()["code"] == "INTERNAL_ERROR"
    assert row_counts(path) == (1, 1, 0, 1)
    headers = {"Authorization": f"Bearer {token}"}
    with ThreadPoolExecutor(max_workers=2) as pool:
        first = pool.submit(client.post, LOGOUT, headers=headers)
        second = pool.submit(client.post, LOGOUT, headers=headers)
        assert sorted([first.result(timeout=10).status_code, second.result(timeout=10).status_code]) == [
            204, 401
        ]


@pytest.mark.parametrize(("role", "resource"), [
    ("Company Representative", "/api/v1/companies/me/internships"),
    ("Moderator", "/api/v1/moderation/internships"),
])
def test_login_returns_trusted_session_for_each_product_role(signup_app, role, resource):
    client, path = signup_app
    if role == "Company Representative":
        email = COMPANY["email"]
        assert client.post(SIGNUP, json=COMPANY).status_code == 201
    else:
        email = "moderator@example.org"
        staff = auth.SignupService(path, Clock())
        staff.bootstrap("admin@example.org", PASSWORD)
        staff.provision_staff("admin@example.org", PASSWORD, email, PASSWORD, role)

    response = client.post(LOGIN, json={"email": email, "password": PASSWORD})
    assert response.status_code == 200
    assert response.headers["cache-control"] == "no-store"
    session = response.json()
    assert set(session) == {"token", "expires_at", "role"}
    assert session["role"] == role
    token = session["token"]
    assert isinstance(token, str) and token
    with read_transaction(path) as connection:
        row = connection.execute(
            "SELECT created_at, expires_at FROM session WHERE token_hash = ?",
            (sha256(token.encode("ascii")).digest(),),
        ).fetchone()
    assert row is not None
    assert session["expires_at"] == row["expires_at"]
    assert datetime.fromisoformat(session["expires_at"]) - datetime.fromisoformat(
        row["created_at"]
    ) == timedelta(hours=24)
    assert client.get(resource, headers={"Authorization": f"Bearer {token}"}).status_code == 200
