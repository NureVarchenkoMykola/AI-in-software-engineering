import sqlite3
from datetime import timedelta

import pytest
from test_application_status import transition_snapshot
from test_applications import application_app as application_app
from test_applications import apply, internship, register
from test_catalogue import moderator_headers

from app.clock import Clock, format_utc
from app.data.uow import WriteTransaction, read_transaction, write_transaction

PATH = "/api/v1/companies/me/internships/{internship_id}/candidates/{reference}/status-commands"
FIELDS = {
    "full_name", "application_reference", "application_status", "skills", "interests",
    "contact_email", "phone_number",
}
STATUSES = ("Draft", "Submitted", "Under Review", "Interview", "Accepted", "Rejected", "Withdrawn")


def _state(path):
    with read_transaction(path) as connection:
        return tuple(
            [dict(row) for row in connection.execute(query)]
            for query in (
                "SELECT * FROM application ORDER BY id",
                "SELECT * FROM application_status_history ORDER BY id",
                "SELECT * FROM accepted_notification ORDER BY id",
            )
        )


def _seed(client, path, student, identifier, status):
    initial = "Draft" if status == "Draft" else "Submitted"
    response = apply(client, student, identifier, initial)
    assert response.status_code == 201
    reference = response.json()["application_reference"]
    if status != initial:
        with write_transaction(path) as transaction:
            transaction.connection.execute(
                "UPDATE application SET status = ? WHERE reference = ?", (status, reference),
            )
            transaction.commit()
    return reference


def _command(client, headers, url, expected, target):
    return client.post(url, headers=headers, json={"expected_status": expected, "target_status": target})


@pytest.mark.parametrize(("source", "target"), [
    ("Submitted", "Under Review"), ("Under Review", "Interview"), ("Under Review", "Rejected"),
    ("Interview", "Accepted"), ("Interview", "Rejected"),
])
@pytest.mark.parametrize("internship_status", ["Published", "Closed"])
def test_company_transitions_stay_valid_after_closure_and_expiry(
    application_app, source, target, internship_status,
):
    client, path, company, student, wall = application_app
    identifier = internship(client, path, company, places=1)
    reference = _seed(client, path, student, identifier, source)
    if target == "Accepted":
        other = register(client, "already-accepted@example.org", "Student")
        existing = _seed(client, path, other, identifier, "Interview")
        assert _command(
            client, company, PATH.format(internship_id=identifier, reference=existing),
            "Interview", "Accepted",
        ).status_code == 200
    assert client.patch("/api/v1/students/me/profile", headers=student, json={
        "full_name": "Current Candidate", "academic_group": "Private Group",
        "skills": ["SQLite"], "interests": ["Internships"],
    }).status_code == 200
    with write_transaction(path) as transaction:
        transaction.connection.execute(
            "UPDATE internship SET status = ? WHERE id = ?", (internship_status, identifier),
        )
        transaction.commit()
    before_rows, before_history, before_notices = _state(path)
    wall[0] += timedelta(seconds=1)
    timestamp = format_utc(wall[0])
    url = PATH.format(internship_id=identifier, reference=reference)
    result = _command(client, company, url, source, target)
    assert result.status_code == 200 and result.headers["cache-control"] == "no-store"
    assert result.json() == {
        "full_name": "Current Candidate", "application_reference": reference, "application_status": target,
        "skills": ["SQLite"], "interests": ["Internships"], "contact_email": None, "phone_number": None,
    }
    rows, history, notifications = _state(path)
    original = next(row for row in before_rows if row["reference"] == reference)
    assert rows == [
        row | {"status": target, "updated_at": timestamp} if row["id"] == original["id"] else row
        for row in before_rows
    ]
    assert history[:-1] == before_history
    assert history[-1] == {
        "id": before_history[-1]["id"] + 1, "application_id": original["id"],
        "previous_status": source, "new_status": target, "changed_at": timestamp,
        "initiator_role": "Company Representative",
    }
    if target == "Accepted":
        assert notifications[:-1] == before_notices
        assert notifications[-1] == {
            "id": before_notices[-1]["id"] + 1, "application_id": original["id"],
            "created_at": timestamp, "read_at": None,
        }
        with read_transaction(path) as connection:
            owner = connection.execute(
                """SELECT a.student_id FROM accepted_notification AS n
                   JOIN application AS a ON a.id = n.application_id WHERE n.id = ?""",
                (notifications[-1]["id"],),
            ).fetchone()
            assert owner["student_id"] == original["student_id"]
        details = client.get(
            f"/api/v1/students/me/applications/{reference}", headers=student,
        )
        assert details.status_code == 200 and details.json()["application_status"] == "Accepted"
    else:
        assert notifications == before_notices
    repeat = _command(client, company, url, source, target)
    assert repeat.status_code == 409 and repeat.json()["code"] == "STALE_STATE"
    assert _state(path) == (rows, history, notifications)


@pytest.mark.parametrize(("status", "target"), [
    ("Withdrawn", "Accepted"), ("Accepted", "Rejected"), ("Rejected", "Interview"),
    ("Submitted", "Accepted"), ("Under Review", "Under Review"), ("Interview", "Draft"),
])
def test_forbidden_company_command_is_read_only(application_app, status, target):
    client, path, company, student, _ = application_app
    identifier = internship(client, path, company)
    reference = _seed(client, path, student, identifier, status)
    before = _state(path)
    response = _command(client, company, PATH.format(internship_id=identifier, reference=reference), status, target)
    assert response.status_code == 409 and response.json()["code"] == "STATE_CONFLICT"
    assert _state(path) == before


def test_reject_with_stale_under_review_expectation_preserves_interview(application_app):
    client, path, company, student, wall = application_app
    identifier = internship(client, path, company)
    reference = _seed(client, path, student, identifier, "Submitted")
    url = PATH.format(internship_id=identifier, reference=reference)
    for source, target in (("Submitted", "Under Review"), ("Under Review", "Interview")):
        wall[0] += timedelta(seconds=1)
        assert _command(client, company, url, source, target).status_code == 200
    before = transition_snapshot(path)
    assert before[0][0]["status"] == "Interview"
    assert before[2] == []
    wall[0] += timedelta(seconds=1)

    response = _command(client, company, url, "Under Review", "Rejected")

    assert response.status_code == 409
    assert response.json()["code"] == "STALE_STATE"
    assert transition_snapshot(path) == before


def test_candidate_command_checks_scope_before_business_input(application_app):
    client, path, company, student, wall = application_app
    other_company = register(client, "another-company@example.org", "Company Representative")
    moderator = moderator_headers(client, path, Clock(lambda: wall[0]))
    owner_internship = internship(client, path, company)
    another = internship(client, path, company)
    foreign_internship = internship(client, path, other_company)
    reference = _seed(client, path, student, owner_internship, "Interview")
    draft = _seed(client, path, student, another, "Draft")
    foreign = _seed(client, path, student, foreign_internship, "Interview")
    ordinary = PATH.format(internship_id=owner_internship, reference=reference)
    before = _state(path)
    cases = (
        (ordinary, {}, 401, "AUTH_REQUIRED"),
        (ordinary, {"Authorization": "Bearer invalid"}, 401, "AUTH_REQUIRED"),
        (ordinary, student, 403, "ROLE_FORBIDDEN"),
        (ordinary, moderator, 403, "ROLE_FORBIDDEN"),
        (ordinary, other_company, 404, "NOT_FOUND"),
        (PATH.format(internship_id=99999, reference=reference), company, 404, "NOT_FOUND"),
        (PATH.format(internship_id=another, reference=reference), company, 404, "NOT_FOUND"),
        (PATH.format(internship_id=another, reference=draft), company, 404, "NOT_FOUND"),
        (PATH.format(internship_id=owner_internship, reference=foreign), company, 404, "NOT_FOUND"),
        (PATH.format(internship_id=owner_internship, reference="APP-999999"), company, 404, "NOT_FOUND"),
        (PATH.format(internship_id="01", reference=reference), company, 422, "VALIDATION_ERROR"),
        (PATH.format(internship_id=owner_internship, reference="APP-000000"), company, 422, "VALIDATION_ERROR"),
        (ordinary + "?unexpected=1", company, 422, "VALIDATION_ERROR"),
    )
    for endpoint, headers, status, code in cases:
        result = client.post(endpoint, headers=headers, json={})
        assert (result.status_code, result.json()["code"]) == (status, code)
        assert set(result.json()) == {"code", "message"}
        assert reference not in result.text
    invalid = _command(client, company, ordinary, "Interview", "Unknown")
    assert invalid.status_code == 422 and invalid.json()["code"] == "VALIDATION_ERROR"
    stale = _command(client, company, ordinary, "Submitted", "Accepted")
    assert stale.status_code == 409 and stale.json()["code"] == "STALE_STATE"
    assert _state(path) == before


@pytest.mark.parametrize("table", ["application_status_history", "accepted_notification"])
def test_accept_rolls_back_if_history_or_notification_insert_fails(application_app, table):
    client, path, company, student, _ = application_app
    identifier = internship(client, path, company)
    reference = _seed(client, path, student, identifier, "Interview")
    with write_transaction(path) as transaction:
        transaction.connection.execute(f"""
            CREATE TRIGGER reject_accept_side_effect BEFORE INSERT ON {table}
            BEGIN SELECT RAISE(ABORT, 'synthetic accept failure'); END
        """)
        transaction.commit()
    before = _state(path)
    response = _command(
        client, company, PATH.format(internship_id=identifier, reference=reference), "Interview", "Accepted",
    )
    assert response.status_code == 500 and response.json()["code"] == "INTERNAL_ERROR"
    assert "synthetic accept failure" not in response.text
    assert _state(path) == before


def test_accept_does_not_replay_after_unknown_commit(application_app, monkeypatch):
    client, path, company, student, _ = application_app
    identifier = internship(client, path, company)
    reference = _seed(client, path, student, identifier, "Interview")
    real_commit = WriteTransaction.commit
    attempts = []

    def fail_after_commit(transaction):
        attempts.append(True)
        real_commit(transaction)
        raise sqlite3.OperationalError("synthetic acknowledgement loss")

    monkeypatch.setattr(WriteTransaction, "commit", fail_after_commit)
    response = _command(
        client, company, PATH.format(internship_id=identifier, reference=reference), "Interview", "Accepted",
    )
    assert response.status_code == 500 and response.json()["code"] == "COMMIT_OUTCOME_UNKNOWN"
    assert "synthetic" not in response.text
    rows, history, notices = _state(path)
    assert len(rows) == len(notices) == 1 and len(history) == 2
    assert rows[0]["status"] == history[-1]["new_status"] == "Accepted"
    assert notices[0]["application_id"] == rows[0]["id"]
    assert attempts == [True]


def test_candidate_command_openapi_matches_contract(application_app):
    client, *_ = application_app
    document = client.get("/openapi.json").json()
    operation = document["paths"][PATH]["post"]
    assert operation["operationId"] == "commandCandidate"
    assert operation["security"] == [{"HTTPBearer": []}]
    assert [(p["name"], p["in"], p["required"]) for p in operation["parameters"]] == [
        ("internship_id", "path", True), ("reference", "path", True),
    ]
    body = operation["requestBody"]
    schema = body["content"]["application/json"]["schema"]
    assert body["required"] and schema["additionalProperties"] is False
    assert set(schema["required"]) == set(schema["properties"]) == {"expected_status", "target_status"}
    assert all(field["enum"] == list(STATUSES) for field in schema["properties"].values())
    assert set(operation["responses"]) == {"200", "400", "401", "403", "404", "409", "413", "415", "422", "500"}
    assert operation["responses"]["200"]["content"]["application/json"]["schema"] == {
        "$ref": "#/components/schemas/CandidateRepresentation",
    }
    assert set(document["components"]["schemas"]["CandidateRepresentation"]["properties"]) == FIELDS


def test_second_accept_preserves_places_and_live_candidate_projection(application_app):
    client, path, company, first, _ = application_app
    second = register(client, "second-candidate@example.org", "Student")
    identifier = internship(client, path, company, places=1)
    references = []
    for student in (first, second):
        created = apply(client, student, identifier, "Submitted")
        assert created.status_code == 201
        reference = created.json()["application_reference"]
        references.append(reference)
        url = PATH.format(internship_id=identifier, reference=reference)
        for previous, target in (
            ("Submitted", "Under Review"),
            ("Under Review", "Interview"),
            ("Interview", "Accepted"),
        ):
            result = _command(client, company, url, previous, target)
            assert result.status_code == 200
            assert result.json()["application_status"] == target

    with read_transaction(path) as connection:
        practice = connection.execute(
            "SELECT status, places FROM internship WHERE id = ?", (identifier,),
        ).fetchone()
        assert tuple(practice) == ("Published", 1)
        applications = connection.execute(
            "SELECT reference, status FROM application WHERE internship_id = ? ORDER BY id",
            (identifier,),
        )
        assert [tuple(row) for row in applications] == [(ref, "Accepted") for ref in references]

    profile = {
        "full_name": "Updated Candidate", "academic_group": "Private Group",
        "contact_email": "updated-contact@example.org", "phone_number": "+380501234567",
        "skills": ["SQLite"], "interests": ["Testing"],
    }
    updated = client.patch("/api/v1/students/me/profile", headers=second, json=profile)
    assert updated.status_code == 200
    response = client.get(f"/api/v1/companies/me/internships/{identifier}/candidates", headers=company)
    assert response.status_code == 200
    body = response.json()
    assert body["withdrawn_history"] == []
    assert [row["application_reference"] for row in body["candidates"]] == references
    assert all(set(row) == FIELDS for row in body["candidates"])
    assert body["candidates"][1] == {
        "application_reference": references[1], "application_status": "Accepted",
        "full_name": "Updated Candidate", "contact_email": "updated-contact@example.org",
        "phone_number": "+380501234567", "skills": ["SQLite"], "interests": ["Testing"],
    }
