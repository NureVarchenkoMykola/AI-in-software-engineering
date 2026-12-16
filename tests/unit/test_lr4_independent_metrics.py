import json
from pathlib import Path

import pytest

from scripts import evaluate_triage as evaluator
from scripts import lr4_freeze as freeze
from scripts.lr4_metrics import metrics

CASES = (
    ("account", "account", "high", ("C-OTHER", "C-ACCOUNT"), None, 18),
    ("account", "backend", "high", ("C-BACKEND",), "timeout", 30),
    ("backend", "backend", "low", ("C-ACCOUNT", "C-BACKEND"), None, 9),
    ("backend", "frontend", "high", ("C-FRONTEND",), "unavailable", 50),
    ("frontend", "frontend", "low", ("C-OTHER",), None, 12),
    ("frontend", "frontend", "high", ("C-FRONTEND",), None, 4),
)


def observations(algorithm):
    rows = []
    for gold, predicted, priority, cards, error, latency in CASES:
        attempts = [{"raw_valid": error is None, "latency_ms": latency - 2}]
        if algorithm == "agent" and error == "timeout":
            attempts.insert(0, {"raw_valid": True, "latency_ms": 1})
        rows.append(
            dict(
                expected_category=gold,
                predicted_category=predicted,
                expected_priority="high",
                predicted_priority=priority,
                selected_card_ids=cards if algorithm == "base" else (),
                algorithm=algorithm,
                provider="mock",
                provider_calls=len(attempts),
                attempts=attempts,
                error_code=error,
                fallback_used=error is not None,
                latency_ms=latency,
            )
        )
    return rows


def assert_ratio(result, numerator, denominator):
    assert (result["numerator"], result["denominator"]) == (numerator, denominator)
    if denominator:
        assert result["value"] == pytest.approx(numerator / denominator)
    else:
        assert result["value"] is None


@pytest.mark.parametrize("algorithm,valid,calls", [("base", 4, 6), ("agent", 5, 7)])
def test_hand_counted_scores(algorithm, valid, calls):
    measured = metrics(observations(algorithm))
    for key, count in (
        ("category_accuracy", 4),
        ("priority_accuracy", 4),
        ("joint_accuracy", 2),
        ("fallback_rate", 2),
        ("error_fallback_rate", 2),
    ):
        assert_ratio(measured[key], count, 6)
    assert_ratio(measured["hit_at_2"], *((3, 6) if algorithm == "base" else (0, 0)))
    assert_ratio(measured["schema_validity"], valid, calls)
    assert measured["provider_calls"] == calls
    assert measured["synthetic_schema"] is True
    assert measured["latency_ms"] == {"count": 6, "median": 15, "maximum": 50}
    assert measured["confusion_matrix"] == {
        "account": dict(account=1, backend=1, frontend=0, other=0),
        "backend": dict(account=0, backend=1, frontend=1, other=0),
        "frontend": dict(account=0, backend=0, frontend=2, other=0),
        "other": dict(account=0, backend=0, frontend=0, other=0),
    }
    assert measured["f1"] == pytest.approx(
        dict(account=2 / 3, backend=1 / 2, frontend=4 / 5, other=0)
    )
    assert measured["macro_f1"] == pytest.approx(59 / 120)


def test_disabled_fallback_and_empty_denominators():
    disabled = [
        dict(
            row,
            provider="disabled",
            provider_calls=0,
            attempts=[],
            fallback_used=True,
            error_code="disabled",
        )
        for row in observations("base")
    ]
    measured = metrics(disabled)
    assert_ratio(measured["fallback_rate"], 6, 6)
    assert_ratio(measured["error_fallback_rate"], 0, 6)
    assert_ratio(measured["schema_validity"], 0, 0)
    assert measured["synthetic_schema"] is False
    empty = metrics([])
    for key in (
        "category_accuracy",
        "priority_accuracy",
        "joint_accuracy",
        "hit_at_2",
        "schema_validity",
        "fallback_rate",
        "error_fallback_rate",
    ):
        assert_ratio(empty[key], 0, 0)
    assert empty["macro_f1"] is empty["f1"] is None
    assert empty["latency_ms"] == {"count": 0, "median": None, "maximum": None}


def test_reference_fields_only_affect_scoring(monkeypatch):
    inputs = []
    original = evaluator.TriageService.run

    def spy(self, title, description):
        inputs.append((title, description))
        return original(self, title, description)

    monkeypatch.setattr(evaluator.TriageService, "run", spy)
    text = ("Кнопка Help", "Кнопка змістилася на один піксель; усі дії працюють.")
    left, right = evaluator.evaluate(
        [
            dict(
                id="first",
                expected_category="frontend",
                expected_priority="low",
                title=text[0],
                description=text[1],
            ),
            dict(
                id="second",
                expected_category="account",
                expected_priority="high",
                title=text[0],
                description=text[1],
            ),
        ],
        "dev",
        "base",
        "disabled",
        "isolation",
    )
    assert inputs == [text, text]
    assert (left["id"], right["id"]) == ("first", "second")
    assert left["joint_correct"] is True and right["joint_correct"] is False
    for key in (
        "predicted_category",
        "predicted_priority",
        "summary",
        "selected_card_ids",
    ):
        assert left[key] == right[key]


def test_freeze_wrong_ref_and_dirty_checkout_fail_before_dataset_read(monkeypatch):
    calls = []

    def fake_git(*args):
        calls.append(args)
        return b" M data/synthetic.jsonl\n" if args[0] == "status" else b"frozen\n"

    def unexpected_read(*args, **kwargs):
        pytest.fail("Guard should reject before reading any file")

    monkeypatch.setattr(freeze, "git", fake_git)
    monkeypatch.setattr(Path, "read_bytes", unexpected_read)
    monkeypatch.setattr(Path, "read_text", unexpected_read)
    with pytest.raises(ValueError, match="Requires --freeze-ref"):
        freeze.verify("lab04-team-baseline")
    assert calls == []
    with pytest.raises(ValueError, match="clean checkout"):
        freeze.verify(freeze.TAG)
    assert [call[0] for call in calls] == ["rev-parse", "rev-parse", "status"]


def test_existing_run_directory_is_untouched(tmp_path):
    folder = tmp_path / "occupied"
    folder.mkdir()
    result = folder / "results.json"
    result.write_text(json.dumps({"sentinel": True}), encoding="utf-8")
    initial = result.read_bytes()
    with pytest.raises(FileExistsError):
        evaluator.main(
            ["--dataset", "dev", "--run-id", "occupied", "--output-dir", str(tmp_path)]
        )
    assert result.read_bytes() == initial
    assert list(folder.iterdir()) == [result]
