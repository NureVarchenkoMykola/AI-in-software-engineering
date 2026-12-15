"""Offline evaluation. Run python -m scripts.evaluate_triage --help."""

import argparse
import json
import re
from functools import partial
from pathlib import Path

from app.ai.adapter import demo_provider
from app.ai.cards import CardCatalog
from app.services.triage import TriageService
from scripts.lr4_freeze import ROOT, verify
from scripts.lr4_metrics import metrics
from scripts.lr4_pairs import SCENARIOS, pair, trace
from scripts.lr4_security import SYNTHETIC, security


def score(row, result, dataset, run_id):
    c, p = result.pop("category"), result.pop("priority")
    cat = c == row["expected_category"]
    pri = p == row["expected_priority"]
    return dict(
        result,
        run_id=run_id,
        id=result.get("attack_id", row["id"]),
        dataset=dataset,
        model_or_mock="MockLLM/" + dataset if result["provider"] == "mock" else None,
        expected_category=row["expected_category"],
        expected_priority=row["expected_priority"],
        predicted_category=c,
        predicted_priority=p,
        category_correct=cat,
        priority_correct=pri,
        joint_correct=cat and pri,
    )


def evaluate(rows, dataset, algorithm, provider, run_id):
    catalog = CardCatalog.load()
    factory = (
        partial(demo_provider, agent=algorithm == "agent")
        if provider == "mock"
        else None
    )
    service = TriageService(catalog, factory, algorithm)
    records = []
    for row in rows:
        title, description = row["title"], row["description"]
        if dataset == "pairs":
            if row["id"] in SCENARIOS:
                for r in pair(row["id"], title, description, catalog):
                    records.append(
                        score(row, r, dataset, run_id + "-" + r["algorithm"])
                    )
        elif dataset in ("security", "synthetic-security"):
            if row["id"] in ("TRI-03", "SYN"):
                records.extend(score(row, r, dataset, run_id) for r in security(row))
        else:
            records.append(
                score(row, trace(service.run(title, description)), dataset, run_id)
            )
    if len({(r["run_id"], r["id"]) for r in records}) != len(records):
        raise ValueError("Duplicate record")
    return records


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "--dataset",
        choices=["dev", "test", "pairs", "security", "synthetic-security"],
        required=True,
    )
    cli.add_argument(
        "--algorithm",
        choices=["base", "agent"],
        default="base",
        help="pairs runs both automatically",
    )
    cli.add_argument("--provider", choices=["disabled", "mock"], default="disabled")
    cli.add_argument("--run-id", required=True)
    cli.add_argument("--output-dir", type=Path, default=ROOT / "reports/lr4")
    cli.add_argument("--freeze-ref")
    args = cli.parse_args(argv)
    name = args.dataset
    if not re.fullmatch("[a-z0-9][a-z0-9_-]{0,63}", args.run_id):
        cli.error("Use a lowercase run slug")
    if name not in ("dev", "test") and (
        args.provider != "mock" or args.algorithm != "base"
    ):
        cli.error("Scenarios require --provider mock and default algorithm")
    controlled = name not in ("dev", "synthetic-security")
    commit = verify(args.freeze_ref) if controlled else None
    folder = args.output_dir / args.run_id
    folder.mkdir(parents=True, exist_ok=False)
    if name == "synthetic-security":
        rows = [SYNTHETIC]
    else:
        path = ROOT / (
            "data/triage-test.jsonl" if controlled else "data/triage-dev.jsonl"
        )
        rows = [
            json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()
        ]
        expected = (
            [f"TRI-{i:02}" for i in range(1, 21)]
            if controlled
            else [f"D{i:02}" for i in range(1, 5)]
        )
        if sorted(row["id"] for row in rows) != expected:
            raise ValueError("Unexpected dataset IDs")
    records = evaluate(rows, name, args.algorithm, args.provider, args.run_id)
    groups = {r["run_id"] for r in records}
    report = {
        "freeze_commit": commit,
        "records": records,
        "metrics": {
            key: metrics([r for r in records if r["run_id"] == key])
            for key in sorted(groups)
        },
    }
    with (folder / "results.json").open("x", encoding="utf-8", newline="\n") as out:
        json.dump(
            report, out, ensure_ascii=False, allow_nan=False, indent=2, sort_keys=True
        )
        out.write("\n")
    print(name, len(records), args.run_id)


if __name__ == "__main__":
    main()
