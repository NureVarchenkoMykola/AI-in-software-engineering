"""Agent API-27 contract with populated nine-table snapshots."""

import json

import pytest
import test_a01_review_regressions as historical
from test_triage import GOOD, checked_post, scenario

from app.ai.adapter import MockLLM, ProviderUnavailable
from app.ai.cards import CardCatalog
from app.config import AppConfig
from app.main import create_app

LOOKUP = '{"action":"lookup_card","card_id":"C-ACCOUNT"}'
ANSWER = {
    "category": "account",
    "priority": "high",
    "summary": "Потрібна перевірка доступу.",
}
FINISH = json.dumps({"action": "finish", "suggestion": ANSWER})


@pytest.mark.parametrize(
    ("mode", "sequence", "error"),
    [
        pytest.param("disabled", [], "disabled", id="disabled"),
        pytest.param("mock", [FINISH], None, id="finish"),
        pytest.param("mock", [LOOKUP, FINISH], None, id="lookup-finish"),
        pytest.param("mock", [LOOKUP, LOOKUP], "invalid_output", id="repeat"),
        pytest.param(
            "mock", ['{"action":"shell"}'], "invalid_output", id="unknown-action"
        ),
        pytest.param(
            "mock",
            [LOOKUP.replace("C-ACCOUNT", "C-BAD")],
            "invalid_output",
            id="unknown-id",
        ),
        pytest.param(
            "mock",
            [LOOKUP.replace("C-ACCOUNT", "../.env")],
            "invalid_output",
            id="path",
        ),
        *[
            pytest.param("mock", prefix + [value], code, id=f"{name}-{len(prefix) + 1}")
            for prefix in ([], [LOOKUP])
            for name, value, code in [
                ("timeout", TimeoutError(), "timeout"),
                ("unavailable", ProviderUnavailable(), "unavailable"),
                ("json", "{", "invalid_output"),
                ("size", "я" * 2049, "invalid_output"),
                ("type", False, "invalid_output"),
                (
                    "extra",
                    json.dumps(
                        {"action": "finish", "suggestion": ANSWER, "command": "noop"}
                    ),
                    "invalid_output",
                ),
                ("missing", '{"action":"finish"}', "invalid_output"),
            ]
        ],
    ],
)
def test_agent_api(tmp_path, mode, sequence, error):
    mock = MockLLM(*sequence)
    with scenario(tmp_path, mock, mode=mode, algorithm="agent") as (
        client,
        path,
        owner,
    ):
        result = checked_post(client, path, owner)
        assert result.status_code == 200
        data = result.json()
        assert data.pop("latency_ms") >= 0
        assert data == {
            "internship_id": 1,
            "suggestion": GOOD if error else ANSWER,
            "source": "rule_based" if error else "mock",
            "fallback_used": error is not None,
            "error_code": error,
            "needs_review": True,
            "selected_card_ids": [],
            "retrieved_card_ids": ["C-ACCOUNT"] if len(sequence) == 2 else [],
            "provider_calls": len(sequence),
        }
        assert len(mock.prompts) == len(sequence) <= 2
        for i, prompt in enumerate(mock.prompts):
            assert (CardCatalog.load().lookup("C-ACCOUNT").text in prompt) == (i == 1)
            for private in (
                owner["Authorization"].split()[1],
                "owner@example.org",
                "Private mentor",
                "Private review",
            ):
                assert private not in prompt


def test_historical_hash_rejects_old_route_change(tmp_path, monkeypatch):
    app = create_app(AppConfig(tmp_path / "unused.db"))
    document = app.openapi()
    original = document["paths"]["/health"]["get"]
    assert original["operationId"] == "health"
    original["operationId"] = "changedHealth"
    monkeypatch.setattr(historical, "create_app", lambda config: app)
    with pytest.raises(AssertionError) as failure:
        historical.test_api_modules_import_and_openapi_matches_ai_draft(tmp_path)
    assert "23746f523f1704f9896051197458703da453b2ee9b8d2491cd754c16d766eb78" in str(
        failure.value
    )
