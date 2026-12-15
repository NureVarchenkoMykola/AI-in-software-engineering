import pytest

from scripts.lr4_metrics import metrics


def sample(
    category="account",
    priority="high",
    cards=("C-ACCOUNT",),
    ms=1,
    error="disabled",
    attempts=(),
    algorithm="base",
):
    return dict(
        expected_category="account",
        expected_priority="high",
        predicted_category=category,
        predicted_priority=priority,
        selected_card_ids=cards,
        retrieved_card_ids=["C-ACCOUNT"],
        latency_ms=ms,
        error_code=error,
        fallback_used=error is not None,
        provider="mock" if attempts else "disabled",
        provider_calls=len(attempts),
        attempts=[{"raw_valid": a} for a in attempts],
        algorithm=algorithm,
    )


def test_four_outcomes():
    rows = [
        sample(),
        sample(priority="low", cards=("C-OTHER", "C-ACCOUNT"), ms=2),
        sample("frontend", cards=("C-OTHER",), ms=6),
        sample("frontend", "low", (), 9),
    ]
    m = metrics(rows)
    for key, n in [
        ("category_accuracy", 2),
        ("priority_accuracy", 2),
        ("joint_accuracy", 1),
        ("hit_at_2", 2),
        ("fallback_rate", 4),
        ("error_fallback_rate", 0),
    ]:
        assert m[key] == dict(numerator=n, denominator=4, value=n / 4)
    assert m["provider_calls"] == 0 and m["schema_validity"] == dict(
        numerator=0, denominator=0, value=None
    )
    assert m["latency_ms"] == dict(count=4, median=4, maximum=9)
    assert metrics(rows[:3])["latency_ms"]["median"] == 2
    assert m["confusion_matrix"]["account"] == dict(
        account=2, frontend=2, backend=0, other=0
    )
    assert m["macro_f1"] == pytest.approx(1 / 6)
    assert m["f1"]["backend"] == 0
    other = dict(sample("other", cards=("C-OTHER",)), expected_category="other")
    assert metrics([other])["hit_at_2"] == dict(numerator=1, denominator=1, value=1)


def test_attempts():
    rows = [
        sample(error="timeout", attempts=(True, False), algorithm="agent"),
        sample(error="unavailable", attempts=(False,), algorithm="agent"),
    ]
    m = metrics(rows)
    assert m["schema_validity"] == dict(numerator=1, denominator=3, value=1 / 3)
    assert m["provider_calls"] == 3 and m["synthetic_schema"]
    assert m["hit_at_2"]["value"] is None
    assert m["error_fallback_rate"] == dict(numerator=2, denominator=2, value=1)
    assert metrics([sample(error=None, attempts=(True,))])["schema_validity"] == dict(
        numerator=1, denominator=1, value=1
    )
    with pytest.raises(ValueError):
        metrics([sample(attempts=(True, True))])


def test_empty():
    m = metrics([])
    assert (
        m["macro_f1"] is m["latency_ms"]["median"] is m["latency_ms"]["maximum"] is None
    )
    assert m["latency_ms"]["count"] == 0
    for key in (
        "joint_accuracy",
        "category_accuracy",
        "priority_accuracy",
        "schema_validity",
        "hit_at_2",
        "fallback_rate",
    ):
        assert m[key] == dict(numerator=0, denominator=0, value=None)
