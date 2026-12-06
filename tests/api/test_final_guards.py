from datetime import timedelta

from test_applications import START, apply, internship, stored
from test_applications import application_app as application_app
from test_catalogue import moderator_headers

from app.clock import Clock, format_utc
from app.data import accounts
from app.data.uow import read_transaction, write_transaction
from app.security import token_digest

STUDENTS = "/api/v1/students/me"
COMPANY = "/api/v1/companies/me/internships"
MODERATION = "/api/v1/moderation/internships"
OWN = STUDENTS + "/applications/APP-999999"
PRACTICE = COMPANY + "/999999"
REVIEW = MODERATION + "/999999"
CATALOGUE = "/api/v1/internships"


def _snapshot(path):
    with read_transaction(path) as connection:
        return tuple(
            connection.execute(statement).fetchall()
            for statement in (
                "SELECT * FROM user_account", "SELECT * FROM session", "SELECT * FROM student_profile",
                "SELECT * FROM company", "SELECT * FROM internship", "SELECT * FROM application",
                "SELECT * FROM application_status_history", "SELECT * FROM internship_status_history",
                "SELECT * FROM accepted_notification",
            )
        )


def test_all_protected_routes_role_matrix(application_app):
    client, path, company, student, wall = application_app
    moderator = moderator_headers(client, path, Clock(lambda: wall[0]))
    admin_token = "A" * 43
    with write_transaction(path) as transaction:
        connection = transaction.connection
        admin_id = connection.execute(
            "SELECT id FROM user_account WHERE role = 'System Administrator'"
        ).fetchone()[0]
        accounts.insert_session(
            connection, admin_id, token_digest(admin_token),
            format_utc(START), format_utc(START + timedelta(days=1)),
        )
        transaction.commit()
    actors = {"S": student, "C": company, "M": moderator, "A": {"Authorization": f"Bearer {admin_token}"}}
    # Missing scoped resources and empty JSON exercise role gates without mutating fixtures.
    endpoints = (
        ("GET", STUDENTS + "/profile", "S", 200), ("PATCH", STUDENTS + "/profile", "S", 422),
        ("GET", CATALOGUE, "SCM", 200), ("GET", CATALOGUE + "/999999", "SCM", 404),
        ("POST", CATALOGUE + "/999999/applications", "S", 404),
        ("GET", STUDENTS + "/applications", "S", 200), ("GET", OWN, "S", 404),
        ("POST", OWN + "/save-draft", "S", 404), ("POST", OWN + "/status-commands", "S", 404),
        ("GET", COMPANY, "C", 200), ("POST", COMPANY, "C", 422),
        ("GET", PRACTICE, "C", 404), ("PATCH", PRACTICE, "C", 404),
        ("POST", PRACTICE + "/commands", "C", 404), ("GET", MODERATION, "M", 200),
        ("GET", REVIEW, "M", 404), ("POST", REVIEW + "/commands", "M", 404),
        ("GET", PRACTICE + "/candidates", "C", 404),
        ("POST", PRACTICE + "/candidates/APP-999999/status-commands", "C", 404),
        ("GET", STUDENTS + "/dashboard", "S", 200),
        ("POST", STUDENTS + "/notifications/999999/mark-read", "S", 404),
    )
    before = _snapshot(path)
    for method, url, allowed, expected in endpoints:
        kwargs = {"json": {}} if method in ("PATCH", "POST") and not url.endswith(("save-draft", "mark-read")) else {}
        if method == "POST" and url == COMPANY:
            kwargs = {"json": {"unexpected": True}}
        if url == REVIEW + "/commands":
            kwargs = {"json": {"action": "approve", "review_revision": 1}}
        assert client.request(method, url, **kwargs).status_code == 401, (method, url)
        for role, headers in actors.items():
            response = client.request(method, url, headers=headers, **kwargs)
            assert response.status_code == (expected if role in allowed else 403), (method, url, role)
    for role in ("Moderator", "System Administrator"):
        assert client.post("/api/v1/auth/signup", json={
            "role": role, "email": "denied-staff@example.org", "password": "Synthetic Denied Staff Password",
        }).status_code == 422
    assert _snapshot(path) == before
    assert client.post("/api/v1/auth/logout").status_code == 401
    assert client.post("/api/v1/auth/logout", headers=actors["A"]).status_code == 403
    for role in "SCM":
        assert client.post("/api/v1/auth/logout", headers=actors[role]).status_code == 204
        assert client.post("/api/v1/auth/logout", headers=actors[role]).status_code == 401


def test_lock_error_is_sanitized_and_distinct_from_business_conflict(application_app, caplog):
    client, path, company, student, _ = application_app
    identifier = internship(client, path, company)
    assert apply(client, student, identifier).status_code == 201
    before = stored(path)
    conflict = apply(client, student, identifier)
    assert conflict.status_code == 409 and conflict.json()["code"] == "APPLY_ACTIVE"
    with write_transaction(path):
        response = apply(client, student, identifier)
    assert response.status_code == 500 and response.json()["code"] == "INTERNAL_ERROR"
    assert set(response.json()) == {"code", "message"}
    for marker in (student["Authorization"], "Synthetic Application Password", str(path),
                   "database is locked", "Traceback", "BEGIN IMMEDIATE"):
        assert marker not in response.text and marker not in caplog.text
    assert stored(path) == before


def test_clock_regression_fails_closed_for_real_core_read_and_write(application_app):
    client, path, company, student, wall = application_app
    identifier = internship(client, path, company)
    draft = apply(client, student, identifier)
    assert draft.status_code == 201
    reference = draft.json()["application_reference"]
    before = _snapshot(path)
    wall[0] -= timedelta(seconds=2)
    for response in (
        client.get(STUDENTS + "/dashboard", headers=student),
        client.post(f"{STUDENTS}/applications/{reference}/status-commands", headers=student,
                    json={"expected_status": "Draft", "target_status": "Submitted"}),
    ):
        assert response.status_code == 500 and response.json()["code"] == "CLOCK_UNSAFE"
    assert _snapshot(path) == before
