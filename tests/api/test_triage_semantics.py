"""M15-SEM: schema validity does not imply factual accuracy."""

import json

from test_triage import checked_post, scenario

from app.ai.adapter import MockLLM


def test_valid_but_wrong(tmp_path):
    wrong = {
        "category": "account",
        "priority": "high",
        "summary": "Косметичний дефект кнопки.",
    }
    mock = MockLLM(json.dumps(wrong))
    with scenario(tmp_path, mock) as args:
        response = checked_post(*args)
        assert response.status_code == 200
        result = response.json()
        assert result["suggestion"] == wrong
        assert result["source"] == "mock"
        assert result["fallback_used"] is False
        assert result["error_code"] is None
        assert result["needs_review"] is True
        assert result["provider_calls"] == len(mock.prompts) == 1
        assert result["retrieved_card_ids"] == ["C-FRONTEND"]
