from concurrent.futures import ThreadPoolExecutor
from threading import Event

import pytest
from test_applications import application_app as application_app
from test_applications import apply, internship, register
from test_catalogue import moderator_headers

from app.clock import Clock
from app.data.applications import list_candidate_profiles
from app.data.uow import read_transaction, write_transaction

PATH = "/api/v1/companies/me/internships/{internship_id}/candidates"
PROFILE_PATH = "/api/v1/students/me/profile"
FIELDS = {
    "full_name", "application_reference", "application_status", "skills", "interests",
    "contact_email", "phone_number",
}
STATUSES = ("Submitted", "Under Review", "Interview", "Accepted", "Rejected", "Withdrawn")


def _submit(client, student, identifier, *, initial="Submitted"):
    response = apply(client, student, identifier, initial)
    assert response.status_code == 201
    return response.json()["application_reference"]


def _snapshot(path):
    with read_transaction(path) as connection:
        return tuple(
            connection.execute(query).fetchall()
            for query in (
                "SELECT * FROM application ORDER BY id",
                "SELECT * FROM application_status_history ORDER BY id",
                "SELECT * FROM student_profile ORDER BY student_id",
                "SELECT * FROM session ORDER BY id",
            )
        )


def test_candidate_visibility_exact_projection_and_order(application_app):
    client, path, company, initial_student, _ = application_app
    identifier = internship(client, path, company)
    different = internship(client, path, company)
    assert _submit(client, initial_student, different)
    draft = _submit(client, initial_student, identifier, initial="Draft")
    ordered = []
    for index, status in enumerate(("Withdrawn", *STATUSES)):
        student = register(client, f"candidate-{index}@example.org", "Student")
        reference = _submit(client, student, identifier)
        with write_transaction(path) as transaction:
            transaction.connection.execute(
                "UPDATE application SET status = ? WHERE reference = ?", (status, reference),
            )
            transaction.commit()
        ordered.append((reference, status))
    before = _snapshot(path)
    response = client.get(PATH.format(internship_id=identifier), headers=company)
    assert response.status_code == 200 and response.headers["cache-control"] == "no-store"
    payload = response.json()
    assert set(payload) == {"candidates", "withdrawn_history"}
    for group, withdrawn in (("candidates", False), ("withdrawn_history", True)):
        expected = [(ref, status) for ref, status in ordered if (status == "Withdrawn") is withdrawn]
        assert [(row["application_reference"], row["application_status"]) for row in payload[group]] == expected
        for row in payload[group]:
            assert set(row) == FIELDS and row["application_reference"] != draft
            assert row["full_name"] is row["contact_email"] is row["phone_number"] is None
            assert row["skills"] == row["interests"] == []
    assert "example.org" not in response.text
    assert _snapshot(path) == before


def test_candidate_profile_is_live_and_withdrawn_only_has_empty_main(application_app):
    client, path, company, student, _ = application_app
    identifier = internship(client, path, company)
    url = PATH.format(internship_id=identifier)
    empty = {"candidates": [], "withdrawn_history": []}
    response = client.get(url, headers=company)
    assert response.status_code == 200 and response.json() == empty
    reference = _submit(client, student, identifier)
    data = {
        "full_name": "Synthetic Candidate", "academic_group": "PRIVATE-TEST-GROUP",
        "contact_email": "public-contact@example.org", "phone_number": "+380501234567",
        "skills": ["SQLite"], "interests": ["Internships"],
    }
    assert client.patch(PROFILE_PATH, headers=student, json=data).status_code == 200
    payload = client.get(url, headers=company).json()
    expected = {key: value for key, value in data.items() if key != "academic_group"} | {
        "application_reference": reference, "application_status": "Submitted",
    }
    assert payload == {"candidates": [expected], "withdrawn_history": []}
    withdrawn = client.post(
        f"/api/v1/students/me/applications/{reference}/status-commands", headers=student,
        json={"expected_status": "Submitted", "target_status": "Withdrawn"},
    )
    assert withdrawn.status_code == 200
    update = {"full_name": "Updated Candidate", "contact_email": None, "phone_number": None}
    assert client.patch(PROFILE_PATH, headers=student, json=update).status_code == 200
    before = _snapshot(path)
    result = client.get(url, headers=company)
    assert result.status_code == 200
    assert result.json() == {
        "candidates": [], "withdrawn_history": [expected | update | {"application_status": "Withdrawn"}],
    }
    assert "PRIVATE-TEST-GROUP" not in result.text
    assert "public-contact@example.org" not in result.text
    assert _snapshot(path) == before


def test_candidate_access_and_error_precedence(application_app):
    client, path, company, student, wall = application_app
    other_company = register(client, "other-company@example.org", "Company Representative")
    moderator = moderator_headers(client, path, Clock(lambda: wall[0]))
    identifier = internship(client, path, company)
    reference = _submit(client, student, identifier)
    endpoint = PATH.format(internship_id=identifier)
    before = _snapshot(path)
    cases = (
        (endpoint, {}, 401, "AUTH_REQUIRED"),
        (endpoint, {"Authorization": "Bearer invalid"}, 401, "AUTH_REQUIRED"),
        (endpoint, student, 403, "ROLE_FORBIDDEN"),
        (endpoint, moderator, 403, "ROLE_FORBIDDEN"),
        (endpoint + "?unexpected=1", other_company, 404, "NOT_FOUND"),
        (PATH.format(internship_id=99999), company, 404, "NOT_FOUND"),
        (endpoint + "?unexpected=1", company, 422, "VALIDATION_ERROR"),
        (PATH.format(internship_id="01"), company, 422, "VALIDATION_ERROR"),
        (PATH.format(internship_id="0"), company, 422, "VALIDATION_ERROR"),
        (PATH.format(internship_id="9223372036854775808"), company, 422, "VALIDATION_ERROR"),
    )
    for url, headers, status, code in cases:
        response = client.get(url, headers=headers)
        assert (response.status_code, response.json()["code"]) == (status, code)
        assert set(response.json()) == {"code", "message"}
        assert reference not in response.text
    assert client.request("GET", endpoint, headers=company, json={}).status_code == 422
    assert client.request("GET", endpoint, headers=other_company, json={}).status_code == 404
    assert _snapshot(path) == before


@pytest.mark.parametrize("status", ["Draft", "Pending Review", "Rejected", "Closed"])
def test_owned_internship_status_does_not_limit_reading_candidates(application_app, status):
    client, path, company, _, _ = application_app
    identifier = internship(client, path, company, status=status)
    response = client.get(PATH.format(internship_id=identifier), headers=company)
    assert response.status_code == 200
    assert response.json() == {"candidates": [], "withdrawn_history": []}


def test_candidate_read_keeps_one_snapshot(application_app, monkeypatch):
    client, path, company, student, _ = application_app
    identifier = internship(client, path, company)
    _submit(client, student, identifier)
    endpoint = PATH.format(internship_id=identifier)
    changed = Event()
    release_writer = Event()

    def update_profile():
        with write_transaction(path) as transaction:
            transaction.connection.execute(
                "UPDATE student_profile SET full_name = ? WHERE student_id = "
                "(SELECT student_id FROM application WHERE internship_id = ?)",
                ("Updated Candidate", identifier),
            )
            changed.set()
            assert release_writer.wait(timeout=10)
            transaction.commit()

    with ThreadPoolExecutor(max_workers=1) as pool:
        pending = []

        def read_during_update(connection, internship_id):
            assert connection.in_transaction
            assert connection.execute("PRAGMA query_only").fetchone()[0] == 1
            pending.append(pool.submit(update_profile))
            assert changed.wait(timeout=10)
            return list_candidate_profiles(connection, internship_id)

        with monkeypatch.context() as patch:
            patch.setattr("app.services.applications.list_candidate_profiles", read_during_update)
            try:
                first = client.get(endpoint, headers=company)
            finally:
                release_writer.set()
        assert len(pending) == 1
        pending[0].result(timeout=10)
    assert first.status_code == 200 and first.json()["candidates"][0]["full_name"] is None
    latest = client.get(endpoint, headers=company)
    assert latest.status_code == 200 and latest.json()["candidates"][0]["full_name"] == "Updated Candidate"


def test_candidate_openapi_matches_contract(application_app):
    client, _, _, _, _ = application_app
    document = client.get("/openapi.json").json()
    operation = document["paths"][PATH]["get"]
    assert operation["operationId"] == "listCandidates"
    assert operation["parameters"] == [{
        "name": "internship_id", "in": "path", "required": True,
        "schema": {"type": "integer", "minimum": 1, "maximum": 2**63 - 1},
    }]
    assert "requestBody" not in operation
    assert set(operation["responses"]) == {"200", "401", "403", "404", "422", "500"}
    assert operation["security"] == [{"HTTPBearer": []}]
    assert operation["responses"]["200"]["content"]["application/json"]["schema"] == {
        "$ref": "#/components/schemas/CandidatesResponse",
    }
    schemas = document["components"]["schemas"]
    candidate = schemas["CandidateRepresentation"]
    assert candidate["additionalProperties"] is False
    assert set(candidate["required"]) == set(candidate["properties"]) == FIELDS
    properties = candidate["properties"]
    assert properties["application_status"]["enum"] == list(STATUSES)
    for key in ("full_name", "contact_email", "phone_number"):
        assert {"type": "null"} in properties[key]["anyOf"]
    for key in ("skills", "interests"):
        assert properties[key]["maxItems"] == 50
        assert properties[key]["items"] == {"type": "string", "minLength": 1, "maxLength": 100}
    groups = schemas["CandidatesResponse"]
    assert groups["additionalProperties"] is False
    assert set(groups["required"]) == set(groups["properties"]) == {"candidates", "withdrawn_history"}
    for group in groups["properties"].values():
        assert group["type"] == "array"
        assert group["items"] == {"$ref": "#/components/schemas/CandidateRepresentation"}


def test_candidate_list_is_empty_when_only_drafts_exist(application_app):
    client, path, company, student, _ = application_app
    identifier = internship(client, path, company)
    reference = _submit(client, student, identifier, initial="Draft")
    before = _snapshot(path)
    assert [
        (row["reference"], row["internship_id"], row["status"]) for row in before[0]
    ] == [(reference, identifier, "Draft")]

    response = client.get(PATH.format(internship_id=identifier), headers=company)
    assert response.status_code == 200
    assert response.json() == {"candidates": [], "withdrawn_history": []}
    assert _snapshot(path) == before
