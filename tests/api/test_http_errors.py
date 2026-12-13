"""DEF-LR2-01 regression and the related privacy/contract checks."""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from starlette.exceptions import HTTPException
from test_internships import URL, create, register, stored
from test_internships import management as management

from app.config import AppConfig
from app.main import create_app

CANDIDATES = "/api/v1/companies/me/internships/{internship_id}/candidates"
COMMAND = CANDIDATES + "/{reference}/status-commands"
CANDIDATE_FIELDS = {
    "full_name", "application_reference", "application_status", "skills", "interests",
    "contact_email", "phone_number",
}


@pytest.mark.parametrize(("method", "url", "allowed"), [
    ("PUT", "/health", {"GET"}),
    ("PUT", "/api/v1/internships", {"GET"}),
    ("GET", "/api/v1/auth/login", {"POST"}),
    ("PUT", CANDIDATES.format(internship_id=1), {"GET"}),
    ("GET", COMMAND.format(internship_id=1, reference="APP-000001"), {"POST"}),
])
def test_method_not_allowed_envelope_and_allow(tmp_path: Path, method, url, allowed):
    path = tmp_path / "unused.sqlite3"
    client = TestClient(create_app(AppConfig(path)))
    try:
        response = client.request(method, url)
        assert response.status_code == 405
        assert {item.strip() for item in response.headers["allow"].split(",")} == allowed
        assert response.json() == {
            "code": "METHOD_NOT_ALLOWED", "message": "Метод недоступний",
        }
        assert response.headers["cache-control"] == "no-store"
        assert not path.exists()
    finally:
        client.close()


@pytest.mark.parametrize("status", [401, 403, 404, 409, 422, 500])
def test_other_framework_http_errors_keep_default_handler(tmp_path: Path, status):
    app = create_app(AppConfig(tmp_path / "unused.sqlite3"))

    @app.get("/test-http-error")
    def raise_error():
        raise HTTPException(status, detail="Synthetic error", headers={"X-Test": "preserved"})

    client = TestClient(app)
    try:
        response = client.get("/test-http-error")
        assert response.status_code == status
        assert response.json() == {"detail": "Synthetic error"}
        assert response.headers["x-test"] == "preserved"
        missing = client.get("/no-such-route")
        assert missing.status_code == 404
        assert missing.json() == {"detail": "Not Found"}
    finally:
        client.close()


def test_err_p03_foreign_and_missing_patch_have_identical_envelopes(management):
    client, path, _ = management
    owner = register(client)
    outsider = register(client, "outsider@example.org")
    draft = create(client, owner, {})
    before = stored(path)
    responses = [
        client.patch(f"{URL}/{identifier}", headers=outsider, json={"places": True})
        for identifier in (draft["internship_id"], 999999)
    ]
    for response in responses:
        assert response.status_code == 404
        assert response.json() == {"code": "NOT_FOUND", "message": "Ресурс не знайдено"}
        assert response.headers["cache-control"] == "no-store"
    assert responses[0].content == responses[1].content
    assert stored(path) == before


def test_api22_api23_openapi_candidate_projection_has_exactly_seven_fields(tmp_path: Path):
    client = TestClient(create_app(AppConfig(tmp_path / "unused.sqlite3")))
    try:
        response = client.get("/openapi.json")
        assert response.status_code == 200
        schema = response.json()
        definitions = schema["components"]["schemas"]
        candidate = definitions["CandidateRepresentation"]
        assert set(candidate["properties"]) == CANDIDATE_FIELDS
        assert set(candidate["required"]) == CANDIDATE_FIELDS
        assert candidate["additionalProperties"] is False
        candidate_ref = {"$ref": "#/components/schemas/CandidateRepresentation"}
        listing = schema["paths"][CANDIDATES]["get"]
        command = schema["paths"][COMMAND]["post"]
        assert listing["operationId"] == "listCandidates"
        assert command["operationId"] == "commandCandidate"
        assert listing["responses"]["200"]["content"]["application/json"]["schema"] == {
            "$ref": "#/components/schemas/CandidatesResponse",
        }
        groups = definitions["CandidatesResponse"]["properties"]
        assert set(groups) == {"candidates", "withdrawn_history"}
        for group in groups.values():
            assert group["type"] == "array"
            assert group["items"] == candidate_ref
        assert command["responses"]["200"]["content"]["application/json"]["schema"] == candidate_ref
        docs = client.get("/docs")
        assert docs.status_code == 200
        assert "/openapi.json" in docs.text and "Swagger UI" in docs.text
    finally:
        client.close()


def test_patch_combined_failures_follow_staged_priority(management):
    from app.data.uow import read_transaction, write_transaction

    client, path, _ = management
    company = register(client)
    student = register(client, "patch-student@example.org", role="Student")
    draft = create(client, company, {})
    identifier = draft["internship_id"]
    detail = f"{URL}/{identifier}"
    profile = "/api/v1/students/me/profile"
    with write_transaction(path) as transaction:
        transaction.connection.execute(
            "UPDATE internship SET status = ? WHERE id = ?", ("Closed", identifier),
        )
        transaction.commit()

    def profiles():
        with read_transaction(path) as connection:
            return [dict(row) for row in connection.execute("SELECT * FROM student_profile")]

    before = stored(path), profiles()
    marker = "synthetic-private-input"
    bad_internship = {"places": marker}
    bad_profile = {"phone_number": marker}
    for url, payload, wrong_role in (
        (detail, bad_internship, student),
        (profile, bad_profile, company),
    ):
        for headers, status, code in (
            ({}, 401, "AUTH_REQUIRED"),
            ({"Authorization": "Bearer invalid"}, 401, "AUTH_REQUIRED"),
            (wrong_role, 403, "ROLE_FORBIDDEN"),
        ):
            response = client.patch(url, headers=headers, json=payload)
            assert response.status_code == status
            assert response.json()["code"] == code
            assert marker not in response.text

    missing = client.patch(f"{URL}/999999", headers=company, json=bad_internship)
    assert missing.status_code == 404
    assert missing.json()["code"] == "NOT_FOUND"
    assert marker not in missing.text

    for url, headers, payload in ((detail, company, bad_internship), (profile, student, bad_profile)):
        invalid = client.patch(url, headers=headers, json=payload)
        assert invalid.status_code == 422
        assert invalid.json()["code"] == "VALIDATION_ERROR"
        assert marker not in invalid.text

    conflict = client.patch(detail, headers=company, json={"places": 2})
    assert conflict.status_code == 409
    assert conflict.json()["code"] == "STATE_CONFLICT"
    assert (stored(path), profiles()) == before
