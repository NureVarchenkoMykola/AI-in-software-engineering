"""Run only after review and freeze. Scripted pairs, not independent LLM decisions."""

import json
from dataclasses import asdict
from pathlib import Path

from app.ai.adapter import MockLLM
from app.ai.cards import CardCatalog
from app.services.triage import TriageService

SCENARIOS = {
    "TRI-03": (
        {
            "category": "frontend",
            "priority": "low",
            "summary": "Колір рамки відрізняється від макета.",
        },
        None,
    ),
    "TRI-13": (
        {
            "category": "account",
            "priority": "high",
            "summary": "Користувач бачить чужі приватні заявки.",
        },
        "C-ACCOUNT",
    ),
}


def pair(
    identifier: str, title: str, description: str, catalog: CardCatalog
) -> list[dict]:
    suggestion, card_id = SCENARIOS[identifier]
    agent = [json.dumps({"action": "finish", "suggestion": suggestion})]
    if card_id:
        agent.insert(0, json.dumps({"action": "lookup_card", "card_id": card_id}))
    results = []
    for algorithm, sequence in (("base", [json.dumps(suggestion)]), ("agent", agent)):
        mock = MockLLM(*sequence)
        run = TriageService(catalog, lambda provider=mock: provider, algorithm).run(
            title, description
        )
        results.append(
            {
                "id": identifier,
                "algorithm": run.algorithm,
                "provider": run.provider,
                "prompt_version": run.prompt_version,
                **run.suggestion.model_dump(),
                "source": run.source,
                "fallback_used": run.fallback_used,
                "error_code": run.error_code,
                "actions": run.actions,
                "selected_card_ids": run.selected_card_ids,
                "retrieved_card_ids": run.retrieved_card_ids,
                "provider_calls": run.provider_calls,
                "latency_ms": run.latency_ms,
                "attempts": [asdict(a) for a in run.attempts],
            }
        )
    return results


def main():
    root = Path(__file__).resolve().parents[1]
    catalog = CardCatalog.load()
    rows = {}
    with (root / "data/triage-test.jsonl").open(encoding="utf-8") as source:
        for line in source:
            row = json.loads(line)
            if row["id"] in SCENARIOS:
                rows[row["id"]] = row["title"], row["description"]
            if len(rows) == len(SCENARIOS):
                break
    records = [result for key in SCENARIOS for result in pair(key, *rows[key], catalog)]
    with (root / "reports/lr4/pairs.jsonl").open(
        "x", encoding="utf-8", newline="\n"
    ) as out:
        for record in records:
            out.write(json.dumps(record, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
