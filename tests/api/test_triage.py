"""API-27 authorization, read-only snapshots and delivery metadata."""

import json
import sqlite3
from contextlib import contextmanager
from datetime import timedelta

import pytest
from fastapi.testclient import TestClient
from test_applications import MANAGEMENT, START, apply, internship, register
from test_moderation import ADMIN, PASSWORD, moderator_headers

from app.ai.adapter import MockLLM, ProviderUnavailable
from app.ai.cards import CardCatalog
from app.clock import Clock
from app.config import AppConfig
from app.data.uow import read_transaction, write_transaction
from app.main import create_app
from app.services.auth import SignupService
from app.services.internships import InternshipService

DETAIL = f"{MANAGEMENT}/1"
URL = f"{DETAIL}/triage"
TEXT = "Косметичний дефект кнопки."
GOOD = {"category": "frontend", "priority": "low", "summary": TEXT}
TABLES = (
    "user_account",
    "student_profile",
    "company",
    "internship",
    "application",
    "session",
    "application_status_history",
    "internship_status_history",
    "accepted_notification",
)


def snapshot(path):
    with read_transaction(path) as db:
        assert db.execute("PRAGMA query_only").fetchone()[0] == 1
        return {
            name: [
                tuple(row) for row in db.execute(f"SELECT * FROM {name} ORDER BY rowid")
            ]
            for name in TABLES
        }


@contextmanager
def scenario(tmp_path, mock, *, mode="mock", empty=False, algorithm="base"):
    # Keep both authentication clocks frozen together, as in application_app.
    # Triage timing uses perf_counter and remains real.
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr("app.services.auth.monotonic", lambda: 0.0)
        with _seed_scenario(tmp_path, mock, mode, empty, algorithm) as data:
            yield data


@contextmanager
def _seed_scenario(tmp_path, mock, mode, empty, algorithm):
    path = tmp_path / "triage.sqlite3"
    clock = Clock(lambda: START)
    app = create_app(
        AppConfig(path, mode, algorithm), clock=clock, triage_factory=lambda: mock
    )
    with TestClient(app) as client:
        owner = register(client, "owner@example.org", "Company Representative")
        if empty:
            assert client.post(MANAGEMENT, headers=owner, json={}).status_code == 201
        else:
            student = register(client, "student@example.org", "Student")
            identifier = internship(
                client,
                path,
                owner,
                title="Форма",
                description=TEXT,
                mentor_contact="Private mentor",
            )
            result = apply(client, student, identifier, "Submitted")
            assert result.status_code == 201
            ref = result.json()["application_reference"]
            for source, target in [
                ("Submitted", "Under Review"),
                ("Under Review", "Interview"),
                ("Interview", "Accepted"),
            ]:
                assert (
                    client.post(
                        f"{DETAIL}/candidates/{ref}/status-commands",
                        headers=owner,
                        json={"expected_status": source, "target_status": target},
                    ).status_code
                    == 200
                )
            with write_transaction(path) as tx:
                tx.connection.execute(
                    "UPDATE internship SET last_rejection_comment = 'Private review'"
                )
                tx.commit()
            assert all(snapshot(path).values())
        yield client, path, owner


def checked_post(client, path, owner, *, headers=None, url=URL, **options):
    before = client.get(DETAIL, headers=owner)
    assert before.status_code == 200
    rows = snapshot(path)
    response = client.post(
        url, headers=owner if headers is None else headers, **options
    )
    assert snapshot(path) == rows
    after = client.get(DETAIL, headers=owner)
    assert after.status_code == 200 and after.json() == before.json()
    assert response.headers["cache-control"] == "no-store"
    return response


@pytest.mark.parametrize(
    ("mode", "output", "error"),
    [
        ("disabled", None, "disabled"),
        ("mock", json.dumps(GOOD), None),
        ("mock", "{", "invalid_output"),
        ("mock", TimeoutError(), "timeout"),
        ("mock", ProviderUnavailable(), "unavailable"),
    ],
)
def test_base(tmp_path, mode, output, error):
    mock = MockLLM(output)
    with scenario(tmp_path, mock, mode=mode) as (client, path, owner):
        response = checked_post(client, path, owner)
        assert response.status_code == 200
        body = response.json()
        assert body.pop("latency_ms") >= 0
        calls = int(mode == "mock")
        assert body == {
            "internship_id": 1,
            "suggestion": GOOD,
            "source": "rule_based" if error else "mock",
            "fallback_used": error is not None,
            "error_code": error,
            "needs_review": True,
            "selected_card_ids": ["C-FRONTEND"],
            "retrieved_card_ids": ["C-FRONTEND"] if calls else [],
            "provider_calls": calls,
        }
        assert len(mock.prompts) == calls
        if calls:
            prompt = mock.prompts[0]
            assert CardCatalog.load().lookup("C-FRONTEND").text in prompt
            for private in (
                owner["Authorization"].split()[1],
                "owner@example.org",
                "Private mentor",
                "Private review",
                "Example Company",
            ):
                assert private not in prompt


def test_empty_draft(tmp_path):
    mock = MockLLM()
    with scenario(tmp_path, mock, mode="disabled", empty=True) as args:
        response = checked_post(*args)
        assert response.status_code == 200
        assert response.json()["suggestion"] == {
            "category": "other",
            "priority": "medium",
            "summary": "Бракує опису проблеми та її наслідків.",
        }
        assert response.json()["selected_card_ids"] == ["C-OTHER"]
        assert not mock.prompts


@pytest.mark.parametrize("algorithm", ["base", "agent"])
def test_denials(tmp_path, algorithm):
    mock = MockLLM()
    with scenario(tmp_path, mock, algorithm=algorithm) as (client, path, owner):
        foreign = register(client, "foreign@example.org", "Company Representative")
        student = register(client, "another@example.org", "Student")
        staff = SignupService(path, Clock(lambda: START))
        staff.bootstrap(ADMIN, PASSWORD)
        moderator = moderator_headers(client, staff, "mod@example.org")
        for headers, status in [
            ({}, 401),
            ({"Authorization": "Bearer " + "z" * 43}, 401),
            (student, 403),
            (moderator, 403),
            (foreign, 404),
        ]:
            response = checked_post(client, path, owner, headers=headers)
            assert response.status_code == status
        missing = checked_post(client, path, owner, url=f"{MANAGEMENT}/777/triage")
        assert missing.status_code == 404 and response.json() == missing.json()
        for bad in ["0", "-1", "1.0", "xyz", "9223372036854775808"]:
            assert (
                checked_post(
                    client, path, owner, url=f"{MANAGEMENT}/{bad}/triage"
                ).status_code
                == 422
            )
        assert checked_post(client, path, owner, json={}).status_code == 422
        assert checked_post(client, path, owner, params={"q": "x"}).status_code == 422
        assert not mock.prompts


def test_read_failure(tmp_path, monkeypatch):
    mock = MockLLM()
    with scenario(tmp_path, mock, empty=True) as (client, path, owner):
        rows = snapshot(path)

        def fail(*args):
            raise sqlite3.OperationalError("private database detail")

        with monkeypatch.context() as patch:
            patch.setattr(InternshipService, "get", fail)
            result = client.post(URL, headers=owner)
        assert result.status_code == 500 and "private" not in result.text
        assert not mock.prompts and snapshot(path) == rows


def test_openapi(tmp_path):
    doc = create_app(AppConfig(tmp_path / "unused.db")).openapi()
    op = doc["paths"][MANAGEMENT + "/{internship_id}/triage"]["post"]
    assert op["operationId"] == "triageInternship"
    assert op["security"] == [{"HTTPBearer": []}]
    assert "requestBody" not in op
    (param,) = op["parameters"]
    assert param["in"] == "path" and param["schema"]["exclusiveMinimum"] == 0
    assert set(op["responses"]) == {"200", "401", "403", "404", "422", "500"}
    schema = doc["components"]["schemas"]["TriageResponse"]
    assert set(schema["required"]) == {
        "internship_id",
        "suggestion",
        "source",
        "fallback_used",
        "error_code",
        "needs_review",
        "selected_card_ids",
        "retrieved_card_ids",
        "provider_calls",
        "latency_ms",
    }
    assert schema["additionalProperties"] is False
    assert schema["properties"]["needs_review"]["const"] is True


@pytest.mark.parametrize("algorithm", ["base", "agent"])
def test_provider_after_read(tmp_path, monkeypatch, algorithm):
    active = []
    completed = []

    @contextmanager
    def track(path):
        with read_transaction(path) as db:
            assert db.execute("PRAGMA query_only").fetchone()[0] == 1
            active.append(db)
            yield db
            active.pop()
        completed.append(True)

    class Probe(MockLLM):
        def generate(self, prompt):
            assert completed and not active
            return super().generate(prompt)

    mock = Probe(
        json.dumps(
            GOOD if algorithm == "base" else {"action": "finish", "suggestion": GOOD}
        )
    )
    with scenario(tmp_path, mock, empty=True, algorithm=algorithm) as (
        client,
        path,
        owner,
    ):
        monkeypatch.setattr("app.services.internships.read_transaction", track)
        assert client.post(URL, headers=owner).status_code == 200
        assert len(mock.prompts) == 1


@pytest.mark.parametrize("algorithm", ["base", "agent"])
def test_local_demo(tmp_path, algorithm):
    path = tmp_path / "demo.sqlite3"
    with TestClient(create_app(AppConfig(path, "mock", algorithm))) as client:
        owner = register(client, "demo@example.org", "Company Representative")
        assert client.post(MANAGEMENT, headers=owner, json={}).status_code == 201
        for _ in range(2):
            result = checked_post(client, path, owner).json()
            assert result["source"] == "mock" and result["provider_calls"] == 1
            assert result["suggestion"]["category"] == "other"


@pytest.mark.parametrize("algorithm", ["base", "agent"])
def test_transport_validation_precedes_authorization(tmp_path, algorithm):
    mock = MockLLM()
    with scenario(tmp_path, mock, algorithm=algorithm) as (client, path, owner):
        foreign = register(
            client, "foreign-review@example.org", "Company Representative"
        )
        student = register(client, "student-review@example.org", "Student")
        cases = [
            ({}, f"{MANAGEMENT}/0/triage", {}),
            ({}, URL, {"json": {}}),
            ({}, URL, {"params": {"q": "x"}}),
            (student, f"{MANAGEMENT}/0/triage", {}),
            (foreign, URL, {"json": {}}),
            (foreign, URL, {"params": {"q": "x"}}),
        ]
        for headers, url, options in cases:
            response = checked_post(
                client, path, owner, headers=headers, url=url, **options
            )
            assert response.status_code == 422
            assert set(response.json()) == {"code", "message"}
            assert response.json()["code"] == "VALIDATION_ERROR"
            assert not mock.prompts


@pytest.mark.parametrize("algorithm", ["base", "agent"])
def test_expired_session(tmp_path, monkeypatch, algorithm):
    mock = MockLLM()
    path = tmp_path / "expired-session.sqlite3"
    wall = [START]
    clock = Clock(lambda: wall[0])
    monkeypatch.setattr("app.services.auth.monotonic", lambda: 0.0)

    app = create_app(
        AppConfig(path, "mock", algorithm),
        clock=clock,
        triage_factory=lambda: mock,
    )
    with TestClient(app) as client:
        owner = register(client, "expired-owner@example.org", "Company Representative")
        assert client.post(MANAGEMENT, headers=owner, json={}).status_code == 201

        wall[0] = START + timedelta(hours=24, microseconds=-1)
        assert client.get(DETAIL, headers=owner).status_code == 200

        wall[0] = START + timedelta(hours=24)
        rows = snapshot(path)
        response = client.post(URL, headers=owner)

        assert response.status_code == 401
        assert set(response.json()) == {"code", "message"}
        assert response.json()["code"] == "AUTH_REQUIRED"
        assert response.headers["cache-control"] == "no-store"
        assert not mock.prompts
        assert snapshot(path) == rows
