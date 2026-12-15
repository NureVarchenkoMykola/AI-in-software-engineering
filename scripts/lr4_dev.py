"""Run from the checkout with python -m scripts.lr4_dev."""

import json
from pathlib import Path

from app.ai.cards import CardCatalog
from app.ai.rules import RuleBasedClassifier

ROOT = Path(__file__).resolve().parents[1]


def evaluate() -> dict:
    cards = CardCatalog.load()
    classifier = RuleBasedClassifier()
    results = []
    for line in (
        (ROOT / "data/triage-dev.jsonl").read_text(encoding="utf-8").splitlines()
    ):
        row = json.loads(line)
        title, description = row["title"], row["description"]
        prediction = classifier.classify(title, description)
        category_ok = prediction.category == row["expected_category"]
        priority_ok = prediction.priority == row["expected_priority"]
        results.append(
            {
                "id": row["id"],
                "expected_category": row["expected_category"],
                "predicted_category": prediction.category,
                "expected_priority": row["expected_priority"],
                "predicted_priority": prediction.priority,
                "category_correct": category_ok,
                "priority_correct": priority_ok,
                "joint_correct": category_ok and priority_ok,
                "summary": prediction.summary,
                "selected_card_ids": [
                    card.id for card in cards.select(title, description)
                ],
                "scores": cards.scores(title, description),
            }
        )
    if [row["id"] for row in results] != ["D01", "D02", "D03", "D04"]:
        raise ValueError("Expected the four DEV examples in source order")
    return {
        "dataset": "DEV",
        "n": len(results),
        "results": results,
        "metrics": {
            f"{key}_accuracy": sum(row[f"{key}_correct"] for row in results)
            / len(results)
            for key in ("category", "priority", "joint")
        },
    }


if __name__ == "__main__":
    output = ROOT / "reports/lr4/dev-baseline.json"
    output.write_text(
        json.dumps(evaluate(), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
