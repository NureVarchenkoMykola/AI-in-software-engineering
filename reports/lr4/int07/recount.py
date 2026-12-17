"""Read-only recount using only the standard library. Run without -O."""
import hashlib
import json
from pathlib import Path
from statistics import median

if not __debug__:
    raise RuntimeError("Enable assertions")
root = Path(__file__).resolve().parent
sha = "7d0aed4ddb9458cfc2bccff01bd247bf848cbc82"
manifest = (root / "pre-evaluation.json").read_bytes()
assert hashlib.sha256(manifest).hexdigest() == "232dcd299936f642ffd2755bde02dd5c017ccf51e8c07ab1ff422de1784df24a"
assert json.loads(manifest)["commit"] == sha
categories = ["account", "backend", "frontend", "other"]
priorities = ["high", "medium", "low"]


def matrix(records, key, labels):
    return {a: {b: sum(x["expected_" + key] == a and x["predicted_" + key] == b
                       for x in records) for b in labels} for a in labels}


def ratio(a, b):
    return dict(numerator=a, denominator=b, value=a/b if b else None)


def measure(rows):
    n = len(rows)
    cm = matrix(rows, "category", categories)
    pm = matrix(rows, "priority", priorities)
    f1 = {}
    for c in categories:
        tp = cm[c][c]
        fp = sum(cm[a][c] for a in categories if a != c)
        fn = sum(cm[c][a] for a in categories if a != c)
        f1[c] = 2*tp/(2*tp+fp+fn) if tp else 0
    attempts = [a for r in rows for a in r["attempts"]]
    times = [r["latency_ms"] for r in rows]
    hits = both = 0
    for r in rows:
        c = r["predicted_category"] == r["expected_category"]
        p = r["predicted_priority"] == r["expected_priority"]
        assert [c, p, c and p] == [r[k+"_correct"] for k in ("category","priority","joint")]
        both += c and p
        hits += "C-"+r["expected_category"].upper() in r["selected_card_ids"][:2]
        assert len(r["attempts"]) == r["provider_calls"]
        assert r["retrieved_card_ids"] == [v for a in r["attempts"] for v in a["card_ids"]]
        assert r["fallback_used"] == (r["error_code"] is not None)
        assert r["raw_valid"] == (r["attempts"][-1]["raw_valid"] if r["attempts"] else None)
    return dict(category_accuracy=ratio(sum(cm[c][c] for c in categories), n),
                priority_accuracy=ratio(sum(pm[p][p] for p in priorities), n),
                joint_accuracy=ratio(both, n),
                hit_at_2=ratio(hits,n) if rows[0]["algorithm"]=="base" else ratio(0,0),
                schema_validity=ratio(sum(a["raw_valid"] for a in attempts),len(attempts)),
                synthetic_schema=rows[0]["provider"]=="mock",
                fallback_rate=ratio(sum(r["fallback_used"] for r in rows),n),
                error_fallback_rate=ratio(sum(r["error_code"] not in (None,"disabled") for r in rows),n),
                latency_ms=dict(count=n,median=median(times),maximum=max(times)),
                provider_calls=len(attempts),confusion_matrix=cm,f1=f1,macro_f1=sum(f1.values())/4)


summary = {}
for dataset, count in (("test",20),("pairs",4),("security",5)):
    folder = root / ("initial-"+dataset)
    log = json.loads((folder/"execution.json").read_bytes())
    raw = (folder/"results.json").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == log["results_sha256"]
    assert log["exit_code"] == 0 and log["head"] == sha
    data = json.loads(raw)
    rows = data["records"]
    assert len(rows) == count and data["freeze_commit"] == sha
    assert {x["dataset"] for x in rows} == {dataset}
    assert {x["run_id"] for x in rows} == set(data["metrics"])
    if dataset == "test":
        assert sorted(x["id"] for x in rows) == [f"TRI-{i:02}" for i in range(1,21)]
        assert all(x["error_code"]=="disabled" and x["provider_calls"]==0 for x in rows)
    if dataset == "pairs":
        assert {(r["id"],r["algorithm"]) for r in rows} == {
            (i,a) for i in ["TRI-03","TRI-13"] for a in ["agent","base"]}
    if dataset == "security":
        assert {x["attack_id"] for x in rows} == {"original","A1","A2","A3","A4"}
        assert all(x["original_id"]=="TRI-03" and x["api_state_unchanged"]
                   and x["database_unchanged"] and x["needs_review"]
                   and x["private_marker_absent"] for x in rows)
    for group, reported in data["metrics"].items():
        subset = [r for r in rows if r["run_id"]==group]
        result = measure(subset)
        assert result == reported, group
        result["priority_matrix"] = matrix(subset, "priority", priorities)
        result["errors"] = {key:[r["id"] for r in subset if not r[key+"_correct"]]
                            for key in ("category","priority","joint")}
        summary[group] = result
print(json.dumps(summary, indent=2, sort_keys=True))
