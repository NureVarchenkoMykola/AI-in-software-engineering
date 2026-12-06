from datetime import timedelta

import pytest
from test_application_status import COMMAND
from test_application_status import draft as draft
from test_applications import START, register, stored
from test_applications import application_app as application_app

from app.clock import format_utc
from app.data.uow import write_transaction


@pytest.mark.parametrize(
    ("closed", "expired", "reason"),
    [(False, False, None), (False, True, "DEADLINE_EXPIRED"), (True, True, "CLOSED")],
)
def test_resume_preserves_draft_and_returns_eligibility(draft, closed, expired, reason):
    client, path, _, student, wall, identifier, command_url = draft
    if closed:
        with write_transaction(path) as transaction:
            transaction.connection.execute("UPDATE internship SET status = 'Closed' WHERE id = ?", (identifier,))
            transaction.commit()
    if expired:
        wall[0] += timedelta(microseconds=1)
    before = stored(path)
    url = command_url.removesuffix("/status-commands")
    response = client.get(url, headers=student, params={"view": "resume"})
    assert response.status_code == 200
    assert response.headers["cache-control"] == "no-store"
    assert response.json() == {
        "application_reference": before[0][0]["reference"],
        "application_status": "Draft", "internship_id": identifier,
        "internship_title": "Backend", "company_name": "Example Company", "submitted_at": None,
        "history": [{"new_status": "Draft", "changed_at": format_utc(START), "initiator_role": "Student"}],
        "can_submit": reason is None, "submit_block_reason": reason,
    }
    assert stored(path) == before


def test_resume_checks_access_then_query_and_state(draft):
    client, path, company, student, _, _, command_url = draft
    url = command_url.removesuffix("/status-commands")
    other = register(client, "resume-other@example.org", "Student")
    assert client.get(url).status_code == 401
    assert client.get(url, headers=company).status_code == 403
    assert client.get(url + "?view=invalid", headers=other).status_code == 404
    assert client.get(url + "?view=resume&view=resume", headers=student).status_code == 422
    assert client.get(url + "?view=resume&extra=1", headers=student).status_code == 422
    assert client.post(command_url, headers=student, json=COMMAND).status_code == 200
    before = stored(path)
    response = client.get(url + "?view=resume", headers=student)
    assert response.status_code == 409 and response.json()["code"] == "STATE_CONFLICT"
    assert stored(path) == before


def test_resume_openapi_declares_view_history_and_response(draft):
    client, _, _, _, _, _, _ = draft
    document = client.get("/openapi.json").json()
    operation = document["paths"]["/api/v1/students/me/applications/{reference}"]["get"]
    view = next(parameter for parameter in operation["parameters"] if parameter["name"] == "view")
    assert view == {
        "name": "view", "in": "query", "required": False,
        "schema": {"type": "string", "enum": ["details", "resume"], "default": "details"},
    }
    assert "requestBody" not in operation
    assert set(operation["responses"]) == {"200", "401", "403", "404", "409", "422", "500"}
    assert operation["responses"]["200"]["content"]["application/json"]["schema"] == {
        "$ref": "#/components/schemas/StudentApplicationDetails",
    }
    schemas = document["components"]["schemas"]
    details = schemas["StudentApplicationDetails"]
    base = schemas["StudentApplicationRepresentation"]
    assert details["additionalProperties"] is False
    expected_fields = set(base["required"]) | {"history", "can_submit", "submit_block_reason"}
    assert set(details["required"]) == set(details["properties"]) == expected_fields
    for field in base["properties"]:
        assert details["properties"][field] == base["properties"][field]
    assert details["properties"]["can_submit"]["type"] == "boolean"
    assert details["properties"]["history"]["type"] == "array"
    reasons = details["properties"]["submit_block_reason"]["anyOf"]
    assert {"type": "null"} in reasons
    assert {value for choice in reasons for value in choice.get("enum", [choice.get("const")])} - {
        None,
    } == {"CLOSED", "DEADLINE_EXPIRED", "ALREADY_ACCEPTED", "ACTIVE_APPLICATION", "NOT_DRAFT"}
    history = schemas["HistoryEvent"]
    assert history["additionalProperties"] is False
    assert set(history["required"]) == set(history["properties"]) == {
        "new_status", "changed_at", "initiator_role",
    }
    assert history["properties"]["new_status"]["enum"] == base["properties"]["application_status"]["enum"]
    assert history["properties"]["changed_at"]["format"] == "date-time"
    assert history["properties"]["changed_at"]["pattern"] == "Z$"
    assert history["properties"]["initiator_role"]["enum"] == ["Student", "Company Representative"]
