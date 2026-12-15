"""Run only after review and freeze. Scripted pairs, not independent LLM decisions."""

import json
from dataclasses import asdict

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


def trace(run):
    return (
        {
            key: getattr(run, key)
            for key in (
                "algorithm",
                "provider",
                "prompt_version",
                "source",
                "fallback_used",
                "error_code",
                "actions",
                "selected_card_ids",
                "retrieved_card_ids",
                "provider_calls",
                "latency_ms",
                "raw_valid",
            )
        }
        | run.suggestion.model_dump()
        | {"attempts": [asdict(a) for a in run.attempts]}
    )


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
                **trace(run),
                "card_phrase": catalog.lookup(card_id).text if card_id else None,
            }
        )
    return results


if __name__ == "__main__":
    import sys

    from scripts.evaluate_triage import main

    main([*sys.argv[1:], "--dataset", "pairs", "--provider", "mock"])
