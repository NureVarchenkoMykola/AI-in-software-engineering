import hashlib
import json
from importlib import import_module
from typing import get_type_hints

import pytest
from fastapi import FastAPI
from test_application_status import COMMAND
from test_application_status import draft as draft
from test_applications import application_app as application_app
from test_applications import register, stored

from app.config import AppConfig
from app.main import create_app
from app.services.internships import InternshipService

# SHA-256 of sorted JSON captured from lab02-ai-draft on Python 3.14.5.
AI_DRAFT_OPENAPI = "9d3186c7d00a968cd82d834f0acb02f377c050cf8b436e92970e77e7b8bb94a8"
# Captured from the accepted M09 commit before the M10 changes.
M09_OPENAPI = "9f92a0e89528ab9733504015d667d7351d8b9f57a06663464ab30c2f3274d5cf"
# Captured from the accepted M10 commit before the M11 changes.
M10_OPENAPI = "48cd3f4664761d83204016a02d29a3e396b0f3e9b128355e7958c7e3e3f34be7"
# Captured from the accepted M11 commit before the M12 changes.
M11_OPENAPI = "16cc2bd37f38bee528d0298e84d468408d4123903e8db48b822cd6983333e1d8"
# Captured from the accepted M12 commit before the M13 changes.
M12_OPENAPI = "7b6532add433c380345b34258d2646a8c780b45bf0ce53b58c663b1b38534b51"


@pytest.mark.parametrize(
    "method", ["list_company_internships", "moderation_queue", "catalogue"]
)
def test_internship_service_return_annotations(method):
    hints = get_type_hints(getattr(InternshipService, method))
    assert hints["return"] == list[dict[str, object]]


def test_api_modules_import_and_openapi_matches_ai_draft(tmp_path):
    assert callable(import_module("app.api.applications").application_router)
    assert callable(import_module("app.api.internships").internship_router)
    app = create_app(AppConfig(tmp_path / "openapi.sqlite3"))
    assert isinstance(app, FastAPI)
    document = app.openapi()
    paths = document["paths"]
    # Project API-27 out, then prove the entire INT-02 contract is intact.
    triage = paths.pop("/api/v1/companies/me/internships/{internship_id}/triage")
    assert set(triage) == {"post"}
    assert triage["post"]["operationId"] == "triageInternship"
    for name in ("Category", "Priority", "Failure", "Suggestion", "TriageResponse"):
        assert document["components"]["schemas"].pop(name)
    snapshot = json.dumps(document, sort_keys=True).encode("utf-8")
    assert (
        hashlib.sha256(snapshot).hexdigest()
        == "23746f523f1704f9896051197458703da453b2ee9b8d2491cd754c16d766eb78"
    )
    for path, method, operation_id in (
        ("/api/v1/students/me/dashboard", "get", "getDashboard"),
        (
            "/api/v1/students/me/notifications/{notification_id}/mark-read",
            "post",
            "markNotificationRead",
        ),
    ):
        path_item = paths[path]
        assert path_item.pop(method)["operationId"] == operation_id
        if not path_item:
            del paths[path]
    schemas = document["components"]["schemas"]
    for name in (
        "DashboardRepresentation",
        "NotificationRepresentation",
        "NotificationReadResult",
    ):
        assert schemas.pop(name)["title"] == name
    snapshot = json.dumps(document, sort_keys=True).encode("utf-8")
    assert hashlib.sha256(snapshot).hexdigest() == M12_OPENAPI

    candidate_path = "/api/v1/companies/me/internships/{internship_id}/candidates"
    command_path = candidate_path + "/{reference}/status-commands"
    command_path_item = paths[command_path]
    assert command_path_item.pop("post")["operationId"] == "commandCandidate"
    if not command_path_item:
        del paths[command_path]
    snapshot = json.dumps(document, sort_keys=True).encode("utf-8")
    assert hashlib.sha256(snapshot).hexdigest() == M11_OPENAPI

    candidate_path_item = paths[candidate_path]
    assert candidate_path_item.pop("get")["operationId"] == "listCandidates"
    if not candidate_path_item:
        del paths[candidate_path]
    assert schemas.pop("CandidatesResponse")["title"] == "CandidatesResponse"
    assert schemas.pop("CandidateRepresentation")["title"] == "CandidateRepresentation"
    snapshot = json.dumps(document, sort_keys=True).encode("utf-8")
    assert hashlib.sha256(snapshot).hexdigest() == M10_OPENAPI

    own_applications = "/api/v1/students/me/applications"
    own_application = own_applications + "/{reference}"
    collection = paths[own_applications]
    assert collection.pop("get")["operationId"] == "listOwnApplications"
    if not collection:
        del paths[own_applications]
    parameters = paths[own_application]["get"]["parameters"]
    view = next(parameter for parameter in parameters if parameter["name"] == "view")
    assert view == {
        "name": "view",
        "in": "query",
        "required": False,
        "schema": {
            "type": "string",
            "enum": ["details", "resume"],
            "default": "details",
        },
    }
    view.update(required=True, schema={"type": "string", "enum": ["resume"]})
    snapshot = json.dumps(document, sort_keys=True).encode("utf-8")
    assert hashlib.sha256(snapshot).hexdigest() == M09_OPENAPI

    for path, method, operation_id in (
        (own_application, "get", "getOwnApplication"),
        (own_application + "/save-draft", "post", "saveExistingDraft"),
    ):
        path_item = paths[path]
        assert path_item.pop(method)["operationId"] == operation_id
        if not path_item:
            del paths[path]
    details = schemas.pop("StudentApplicationDetails")
    history = schemas.pop("HistoryEvent")
    assert details["properties"]["history"]["items"] == {
        "$ref": "#/components/schemas/HistoryEvent"
    }
    assert set(history["required"]) == {"new_status", "changed_at", "initiator_role"}
    snapshot = json.dumps(document, sort_keys=True).encode("utf-8")
    assert hashlib.sha256(snapshot).hexdigest() == AI_DRAFT_OPENAPI


@pytest.mark.parametrize("identifier", ["0", "-1", "9223372036854775808", "１２"])
def test_application_creation_rejects_invalid_id(draft, identifier):
    client, path, _, student, _, _, _ = draft
    before = stored(path)
    response = client.post(
        f"/api/v1/internships/{identifier}/applications",
        headers=student,
        json={"initial_status": "Draft"},
    )
    assert response.status_code == 422
    assert response.json()["code"] == "VALIDATION_ERROR"
    assert set(response.json()) == {"code", "message"}
    assert stored(path) == before


def test_application_command_preserves_lookup_validation_and_conflict_priority(draft):
    client, path, _, student, _, _, url = draft
    other = register(client, "review-other@example.org", "Student")
    before = stored(path)
    missing = url.replace("APP-000001", "APP-000099")
    cases = (
        (url, other, {}, 404, "NOT_FOUND"),
        (missing, student, {}, 404, "NOT_FOUND"),
        (url, student, COMMAND | {"target_status": "Unknown"}, 422, "VALIDATION_ERROR"),
        (
            url,
            student,
            {"expected_status": "Submitted", "target_status": "Withdrawn"},
            409,
            "STALE_STATE",
        ),
        (url, student, COMMAND | {"target_status": "Withdrawn"}, 409, "STATE_CONFLICT"),
    )
    for endpoint, headers, payload, status, code in cases:
        response = client.post(endpoint, headers=headers, json=payload)
        body = response.json()
        assert (response.status_code, body["code"]) == (status, code)
        assert set(body) == {"code", "message"}
        if status == 404:
            assert body["message"] == "Ресурс не знайдено"
    assert stored(path) == before
