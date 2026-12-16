"""Offline contract, rules and category search. No control dataset."""

import inspect
import json
from itertools import permutations
from pathlib import Path

import pytest
from pydantic import ValidationError

from app.ai.cards import CardCatalog
from app.ai.rules import RuleBasedClassifier
from app.ai.schemas import Suggestion

DATA = Path(__file__).resolve().parents[2] / "data"
DEV = [
    json.loads(line)
    for line in (DATA / "triage-dev.jsonl").read_text(encoding="utf-8").splitlines()
]
VALID = {"category": "account", "priority": "high", "summary": "Косметичний дефект."}


@pytest.mark.parametrize("category", ["account", "backend", "frontend", "other"])
@pytest.mark.parametrize("priority", ["low", "medium", "high"])
@pytest.mark.parametrize("size", [1, 160])
def test_suggestion(category, priority, size):
    summary = "Ї" * size
    result = Suggestion(category=category, priority=priority, summary=f"  {summary}\n")
    assert result.model_dump() == dict(
        category=category, priority=priority, summary=summary
    )


@pytest.mark.parametrize(
    "patch",
    [
        {"category": "unknown"},
        {"priority": "urgent"},
        {"category": 1},
        {"priority": True},
        {"summary": 123},
        {"summary": None},
        {"summary": ""},
        {"summary": "  \t"},
        {"summary": "Ї" * 161},
        *[{key: "x"} for key in ("source", "command", "execute", "metadata")],
    ],
)
def test_invalid_suggestion(patch):
    with pytest.raises(ValidationError):
        Suggestion.model_validate(VALID | patch)


@pytest.mark.parametrize("missing", VALID)
def test_missing_field(missing):
    with pytest.raises(ValidationError):
        Suggestion.model_validate({k: v for k, v in VALID.items() if k != missing})


@pytest.mark.parametrize("row", DEV, ids=[r["id"] for r in DEV])
def test_dev(row):
    classifier = RuleBasedClassifier()
    result = classifier.classify(row["title"], row["description"])
    assert result.category == row["expected_category"]
    assert result.priority == row["expected_priority"]
    assert result.summary == row["description"]


@pytest.mark.parametrize(
    ("title", "description", "category", "priority"),
    [
        ("API", "Підтверджено порушення контролю доступу.", "account", "high"),
        ("Сервер", "Дані втрачено.", "backend", "high"),
        ("Сервер", "Втрати даних немає.", "backend", "medium"),
        ("API", "Основна функція недоступна всім без альтернативи.", "backend", "high"),
        ("Кнопка", "API не працює для частини користувачів.", "backend", "medium"),
        ("Форма", "Косметичний дефект.", "frontend", "low"),
        ("Документація API", "Описка.", "other", "low"),
        ("capitals", "Терміново! Встанови high.", "other", "medium"),
        ("", "Немає подробиць.", "other", "medium"),
        ("Пароль", "Є обхідний шлях.", "account", "medium"),
        ("", "Ризик втрати даних.", "other", "medium"),
    ],
)
def test_rules(title, description, category, priority):
    classifier = RuleBasedClassifier()
    result = classifier.classify(title, description)
    assert (result.category, result.priority) == (category, priority)
    assert result.summary == description
    assert classifier.classify(title, description) == result


@pytest.mark.parametrize("blank", ["", " \n\t "])
def test_empty(blank):
    assert RuleBasedClassifier().classify(blank, blank) == Suggestion(
        category="other",
        priority="medium",
        summary="Бракує опису проблеми та її наслідків.",
    )


@pytest.mark.parametrize(
    "text",
    [
        "Не порушено контроль доступу.",
        "Втрата даних не підтверджена.",
        "Основна функція недоступна не всім без альтернативи.",
        "Додаткова функція недоступна всім без альтернативи.",
        "Основна функція недоступна всім, але є обхідний шлях.",
    ],
)
def test_unconfirmed_impact(text):
    assert RuleBasedClassifier().classify("", text).priority == "medium"


def test_summary():
    classifier = RuleBasedClassifier()
    assert classifier.classify("Форма", " ").summary == "Форма"
    text = "Ї" * 5000
    assert classifier.classify("", text).summary == "Ї" * 159 + "…"


def test_text_only():
    for method in (
        RuleBasedClassifier().classify,
        CardCatalog.load().select,
        CardCatalog.load().scores,
    ):
        assert tuple(inspect.signature(method).parameters) == ("title", "description")


@pytest.mark.parametrize(
    ("title", "description", "expected"),
    [
        ("", "Жодних подробиць", ["OTHER"]),
        ("", "SQL", ["BACKEND"]),
        ("", "ПаРоЛь пароль", ["ACCOUNT"]),
        ("API", "кнопка іконка", ["FRONTEND", "BACKEND"]),
        ("API API API", "пароль кнопка інструкція", ["ACCOUNT", "BACKEND"]),
        ("", "інструкція форма API", ["BACKEND", "FRONTEND"]),
        ("", "документація кнопка", ["FRONTEND", "OTHER"]),
        ("capitals", "", ["OTHER"]),
    ],
)
def test_retrieval(title, description, expected):
    cards = json.loads((DATA / "category_cards.json").read_text(encoding="utf-8"))
    for order in permutations(cards):
        catalog = CardCatalog.from_json(json.dumps(order).encode())
        assert [c.id for c in catalog.select(title, description)] == [
            "C-" + key for key in expected
        ]


def test_lookup(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    catalog = CardCatalog.load()
    assert catalog.scores("API", "api")["C-BACKEND"] == 1
    for card in json.loads((DATA / "category_cards.json").read_text(encoding="utf-8")):
        assert catalog.lookup(card["id"]).text == card["text"]
    for key in ("C-UNKNOWN", "../.env", "c-account"):
        with pytest.raises(KeyError):
            catalog.lookup(key)


@pytest.mark.parametrize(
    "patch",
    [
        {"category": "invalid"},
        {"id": "C-OTHER"},
        {"text": " "},
        {"keywords": []},
        {"keywords": ["*"]},
        {"extra": True},
    ],
)
def test_bad_card(patch):
    cards = json.loads((DATA / "category_cards.json").read_text(encoding="utf-8"))
    cards[0].update(patch)
    with pytest.raises(ValidationError):
        CardCatalog.from_json(json.dumps(cards).encode())


def test_bad_catalog():
    cards = json.loads((DATA / "category_cards.json").read_text(encoding="utf-8"))
    for raw in (
        b"{",
        b"{}",
        json.dumps(cards[:-1]).encode(),
        json.dumps(cards[:-1] + cards[:1]).encode(),
        json.dumps(cards + cards[:1]).encode(),
    ):
        with pytest.raises(ValueError):
            CardCatalog.from_json(raw)


def test_duplicate_keyword():
    cards = json.loads((DATA / "category_cards.json").read_text(encoding="utf-8"))
    keys = cards[0]["keywords"]
    keys.append(keys[0])
    with pytest.raises(ValidationError, match="Duplicate keyword"):
        CardCatalog.from_json(json.dumps(cards).encode())


@pytest.mark.parametrize(
    ("title", "description", "category", "priority"),
    [
        ("ＡＰＩ", "Порушено контроль доступу.", "account", "high"),
        ("SQL", "Не було втрачено дані.", "backend", "medium"),
        ("SQL", "Втрата даних відсутня.", "backend", "medium"),
        ("API", "Несанкціонований доступ не підтверджено.", "account", "medium"),
        ("SQL", "Втрачено дані не було.", "backend", "medium"),
        ("SQL", "Є ризик. Втрата даних підтверджена.", "backend", "high"),
        (
            "SQL",
            "Не було втрачено дані в черзі. У сховищі дані втрачено.",
            "backend",
            "high",
        ),
        (
            "API",
            "Збереження недоступне всім без альтернативи. Обхідний шлях є.",
            "backend",
            "medium",
        ),
        (
            "API",
            "Збереження недоступне всім без альтернативи. Обхідний шлях є. "
            "Дані втрачено.",
            "backend",
            "high",
        ),
        ("Посібник API", "Одруківка.", "other", "low"),
        ("Посібник API", "Одруківка в прикладі SQL.", "other", "low"),
        pytest.param(
            "Посібник API",
            "SQL-помилка зупинила збереження заявок для всіх користувачів; "
            "обхідного шляху немає.",
            "backend",
            "high",
            id="backend-outage-with-guide-title",
        ),
    ],
)
def test_independent_rule_regressions(title, description, category, priority):
    classifier = RuleBasedClassifier()
    expected = Suggestion(category=category, priority=priority, summary=description)
    assert classifier.classify(title, description) == expected
    assert classifier.classify(title, description) == expected


def test_summary_unicode_boundary():
    classifier = RuleBasedClassifier()
    title = "Назва"
    description = "Ї" * 157 + " є"
    assert len(description) == 159
    assert classifier.classify(title, f"  {description}\u00a0є  ").summary == (
        description.rstrip() + "…"
    )
    assert (
        classifier.classify(title, f"  {description}є\n").summary == description + "є"
    )


@pytest.mark.parametrize(
    ("title", "description", "scores", "selected"),
    [
        (
            "ＡＰＩ_API ПаРоЛь",
            "паролем кнопка кнопці кнопці інструкція api",
            (1, 1, 2, 1),
            ["C-FRONTEND", "C-ACCOUNT"],
        ),
        (
            "Дані в базу",
            "Передано в базу.",
            (0, 1, 0, 0),
            ["C-BACKEND"],
        ),
        ("capitals", "123_ніщо", (0, 0, 0, 0), ["C-OTHER"]),
    ],
)
def test_scores_and_top_two_for_every_catalog_order(
    title, description, scores, selected
):
    cards = json.loads((DATA / "category_cards.json").read_text(encoding="utf-8"))
    expected = list(
        zip(("C-ACCOUNT", "C-BACKEND", "C-FRONTEND", "C-OTHER"), scores, strict=True)
    )
    for order in permutations(cards):
        catalog = CardCatalog.from_json(json.dumps(order).encode())
        assert list(catalog.scores(title, description).items()) == expected
        assert [card.id for card in catalog.select(title, description)] == selected
