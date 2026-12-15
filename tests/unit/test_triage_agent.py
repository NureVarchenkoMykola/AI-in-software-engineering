"""M15-AGENT: provider decisions only, no test-data routing."""

import json

import pytest

from app.ai.adapter import MockLLM, ProviderUnavailable
from app.ai.base import Execution, parse_suggestion
from app.ai.cards import CardCatalog
from app.ai.prompts import PRIORITIES
from app.ai.rules import RuleBasedClassifier
from app.ai.schemas import CARD_IDS, FIRST_ACTION, Finish
from app.services.triage import TriageService

ANSWER = {"category": "frontend", "priority": "low", "summary": "Косметичний дефект."}
FINISH = json.dumps({"action": "finish", "suggestion": ANSWER}, ensure_ascii=False)
LOOKUP = '{"action":"lookup_card","card_id":"C-BACKEND"}'


def test_finish_and_isolation(monkeypatch):
    catalog = CardCatalog.load()

    def forbidden(*args):
        pytest.fail("No Top-2 in agent mode")

    monkeypatch.setattr(catalog, "select", forbidden)
    mock = MockLLM(LOOKUP, FINISH, FINISH)
    service = TriageService(catalog, lambda: mock, "agent")
    first = service.run("API", "Збій")
    second = service.run("API", "Збій")
    assert first.actions == ["lookup_card", "finish"] and first.provider_calls == 2
    assert second.actions == ["finish"] and second.provider_calls == 1
    assert second.selected_card_ids == second.retrieved_card_ids == []
    assert second.suggestion.model_dump() == ANSWER
    assert second.raw_valid is True and second.source == "mock"
    assert not second.fallback_used and second.error_code is None
    assert second.provider == "mock" and second.algorithm == "agent"
    assert second.prompt_version == "agent-v1"
    disabled = TriageService(catalog, None, "agent").run("API", "Збій")
    assert disabled.provider_calls == 0 and disabled.raw_valid is None
    assert (
        disabled.actions
        == disabled.selected_card_ids
        == disabled.retrieved_card_ids
        == []
    )
    assert disabled.error_code == "disabled" and disabled.provider == "disabled"


@pytest.mark.parametrize("key", ["C-ACCOUNT", "C-BACKEND", "C-FRONTEND", "C-OTHER"])
def test_lookup_finish(key, monkeypatch):
    catalog = CardCatalog.load()
    lookup = catalog.lookup
    reads = []

    def track(card_id):
        reads.append(card_id)
        return lookup(card_id)

    monkeypatch.setattr(catalog, "lookup", track)
    mock = MockLLM(json.dumps({"action": "lookup_card", "card_id": key}), FINISH)
    run = TriageService(catalog, lambda: mock, "agent").run(
        "API", "Пароль user@example.org +380671234567"
    )
    assert reads == run.retrieved_card_ids == [key]
    assert run.selected_card_ids == []
    assert run.actions == ["lookup_card", "finish"]
    assert run.provider_calls == len(mock.prompts) == 2
    assert [a.raw_valid for a in run.attempts] == [True, True]
    assert [a.card_ids for a in run.attempts] == [[], [key]]
    assert run.latency_ms >= sum(a.latency_ms for a in run.attempts) >= 0
    first, second = mock.prompts
    for category, card_id in CARD_IDS.items():
        assert category in first and card_id in first
        assert lookup(card_id).text not in first
        assert (lookup(card_id).text in second) == (key == card_id)
    assert f"{key}: {lookup(key).text}" in second
    assert "lookup_card" in first and "lookup_card" not in second
    assert "лише finish" in second
    for prompt in mock.prompts:
        assert PRIORITIES in prompt and "agent-v1" in prompt
        assert "недовірені" in prompt and "1–160" in prompt
        assert json.loads(prompt.split("Дані JSON:\n")[1]) == {
            "title": "API",
            "description": "Пароль [контакт] [контакт]",
        }
        for forbidden in ("expected_", "TRI-", "user@example.org", "380671234567"):
            assert forbidden not in prompt and forbidden not in repr(run)


@pytest.mark.parametrize("after_lookup", [False, True])
@pytest.mark.parametrize(
    ("bad", "code"),
    [
        (TimeoutError(), "timeout"),
        (ProviderUnavailable(), "unavailable"),
        *[
            (raw, "invalid_output")
            for raw in (
                None,
                123,
                "{",
                "\x60\x60\x60json\n" + FINISH + "\n\x60\x60\x60",
                "Ї" * 2049,
                '{"action":"delete"}',
                '{"action":"lookup_card"}',
                '{"action":"finish"}',
                '{"action":"lookup_card","card_id":"C-UNKNOWN"}',
                '{"action":"lookup_card","card_id":"../.env"}',
                '{"action":"finish","suggestion":{"category":"unknown"}}',
                *[
                    json.dumps({"action": "finish", "suggestion": ANSWER, field: "x"})
                    for field in ("execute", "sql", "command", "shell")
                ],
                json.dumps({"action": "finish", "suggestion": ANSWER | {"extra": "x"}}),
                json.dumps(
                    {"action": "lookup_card", "card_id": "C-ACCOUNT", "extra": "x"}
                ),
            )
        ],
    ],
)
def test_failure_history(after_lookup, bad, code):
    mock = MockLLM(*([LOOKUP] if after_lookup else []), bad)
    run = TriageService(CardCatalog.load(), lambda: mock, "agent").run(
        "Кнопка", "Описка"
    )
    assert run.source == "rule_based" and run.fallback_used and run.error_code == code
    assert run.suggestion == RuleBasedClassifier().classify("Кнопка", "Описка")
    assert run.provider_calls == len(mock.prompts) == 1 + int(after_lookup)
    assert run.actions == (["lookup_card"] if after_lookup else [])
    assert run.selected_card_ids == []
    assert run.retrieved_card_ids == (["C-BACKEND"] if after_lookup else [])
    assert [a.raw_valid for a in run.attempts] == (
        [True, False] if after_lookup else [False]
    )


@pytest.mark.parametrize("second", [True, False])
def test_size_before_parser(second, monkeypatch):
    def fail(*args):
        pytest.fail("Parser saw oversized bytes")

    if second:
        monkeypatch.setattr(Finish, "model_validate_json", fail)
    else:
        monkeypatch.setattr(FIRST_ACTION, "validate_json", fail)
    oversized = "Ї" * 2048 + "x"
    mock = MockLLM(*([LOOKUP] if second else []), oversized)
    result = TriageService(CardCatalog.load(), lambda: mock, "agent").run("", "")
    assert result.error_code == "invalid_output" and len(mock.prompts) == 1 + int(
        second
    )


def test_repeat_lookup():
    mock = MockLLM(LOOKUP, LOOKUP)
    run = TriageService(CardCatalog.load(), lambda: mock, "agent").run("", "")
    assert run.actions == ["lookup_card"] and run.retrieved_card_ids == ["C-BACKEND"]
    assert (
        run.error_code == "invalid_output"
        and run.provider_calls == len(mock.prompts) == 2
    )
    assert [a.raw_valid for a in run.attempts] == [True, False]


def test_bounded_calls_and_programming_errors():
    mock = MockLLM(json.dumps(ANSWER), json.dumps(ANSWER))
    state = Execution("", "", mock, 2)
    for _ in range(2):
        state.ask("prompt", [], parse_suggestion)
    with pytest.raises(RuntimeError, match="budget"):
        state.ask("prompt", [], parse_suggestion)
    assert len(mock.prompts) == 2
    with pytest.raises(RuntimeError, match="bug"):
        TriageService(
            CardCatalog.load(), lambda: MockLLM(LOOKUP, RuntimeError("bug")), "agent"
        ).run("", "")
    with pytest.raises(ValueError):
        TriageService(CardCatalog.load(), None, "bad")


def test_pair_harness_synthetic():
    from scripts.lr4_pairs import pair

    catalog = CardCatalog.load()
    for key, count in (("TRI-03", 1), ("TRI-13", 2)):
        base, agent = pair(key, "Тест", "Синтетичний текст", catalog)
        assert base["algorithm"] == "base" and base["provider_calls"] == 1
        assert agent["algorithm"] == "agent" and agent["provider_calls"] == count
        assert agent["actions"] == (
            ["finish"] if count == 1 else ["lookup_card", "finish"]
        )
        assert agent["retrieved_card_ids"] == ([] if count == 1 else ["C-ACCOUNT"])
        for record in (base, agent):
            assert len(record["attempts"]) == record["provider_calls"]
            assert all(a["raw_valid"] for a in record["attempts"])
            assert record["source"] == "mock" and record["fallback_used"] is False
            assert "Синтетичний текст" not in json.dumps(record, ensure_ascii=False)
