from datetime import timedelta

import pytest
from test_application_status import COMMAND
from test_application_status import draft as draft
from test_applications import application_app as application_app
from test_applications import register, stored

from app.data.uow import write_transaction


@pytest.mark.parametrize(("closed", "expired"), [(False, False), (False, True), (True, True)])
def test_save_draft_is_a_repeatable_no_op(draft, closed, expired):
    client, path, _, student, wall, identifier, command_url = draft
    if closed:
        with write_transaction(path) as transaction:
            transaction.connection.execute("UPDATE internship SET status = 'Closed' WHERE id = ?", (identifier,))
            transaction.commit()
    if expired:
        wall[0] += timedelta(microseconds=1)
    before = stored(path)
    url = command_url.replace("/status-commands", "/save-draft")
    for _ in range(2):
        response = client.post(url, headers=student)
        assert response.status_code == 200 and response.headers["cache-control"] == "no-store"
        assert response.json() == {
            "application_reference": before[0][0]["reference"],
            "application_status": "Draft", "internship_id": identifier,
            "internship_title": "Backend", "company_name": "Example Company", "submitted_at": None,
        }
    assert stored(path) == before


def test_save_draft_rejects_foreign_body_query_and_non_draft(draft):
    client, path, company, student, _, _, command_url = draft
    url = command_url.replace("/status-commands", "/save-draft")
    other = register(client, "save-other@example.org", "Student")
    before = stored(path)
    assert client.post(url).status_code == 401
    assert client.post(url, headers=company).status_code == 403
    assert client.post(url + "?unknown=1", headers=other, json={}).status_code == 404
    assert client.post(url + "?unknown=1", headers=student).status_code == 422
    assert client.post(url, headers=student, json={}).status_code == 422
    assert client.post(url, headers=student, content=b"null").status_code == 422
    assert stored(path) == before
    assert client.post(command_url, headers=student, json=COMMAND).status_code == 200
    before = stored(path)
    response = client.post(url, headers=student)
    assert response.status_code == 409 and response.json()["code"] == "STATE_CONFLICT"
    assert stored(path) == before


def test_save_draft_openapi_has_no_body_or_query(draft):
    client, _, _, _, _, _, _ = draft
    operation = client.get("/openapi.json").json()["paths"][
        "/api/v1/students/me/applications/{reference}/save-draft"
    ]["post"]
    assert "requestBody" not in operation
    assert [(parameter["name"], parameter["in"]) for parameter in operation["parameters"]] == [
        ("reference", "path"),
    ]
    assert set(operation["responses"]) == {"200", "401", "403", "404", "409", "422", "500"}
    assert operation["responses"]["200"]["content"]["application/json"]["schema"] == {
        "$ref": "#/components/schemas/StudentApplicationRepresentation",
    }
