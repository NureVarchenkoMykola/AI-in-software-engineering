"""Aggregate one homogeneous run. JSON null means N/A."""

from statistics import median

from app.ai.schemas import CARD_IDS, CATEGORY_ORDER


def ratio(n, d):
    return {"numerator": n, "denominator": d, "value": n / d if d else None}


def metrics(rows):
    n = len(rows)
    modes = {(r["algorithm"], r["provider"]) for r in rows}
    if len(modes) > 1:
        raise ValueError("Split runs by algorithm and provider")
    matrix = {c: dict.fromkeys(CATEGORY_ORDER, 0) for c in CATEGORY_ORDER}
    hits = valid = calls = fallback = errors = cat = pri = joint = 0
    times = []
    for r in rows:
        gold, pred = r["expected_category"], r["predicted_category"]
        matrix[gold][pred] += 1
        correct = gold == pred
        priority = r["expected_priority"] == r["predicted_priority"]
        cat += correct
        pri += priority
        joint += correct and priority
        hits += CARD_IDS[gold] in r["selected_card_ids"][:2]
        attempts = r["attempts"]
        limit = (
            0
            if r["provider"] == "disabled"
            else (2 if r["algorithm"] == "agent" else 1)
        )
        if len(attempts) != r["provider_calls"] or len(attempts) > limit:
            raise ValueError("Invalid attempt count")
        calls += len(attempts)
        valid += sum(a["raw_valid"] for a in attempts)
        fallback += r["fallback_used"]
        errors += r["fallback_used"] and r["error_code"] in (
            "timeout",
            "unavailable",
            "invalid_output",
        )
        times.append(r["latency_ms"])
    f1 = {}
    for c, row in matrix.items():
        denominator = sum(row.values()) + sum(other[c] for other in matrix.values())
        f1[c] = 2 * row[c] / denominator if denominator else 0
    return dict(
        category_accuracy=ratio(cat, n),
        priority_accuracy=ratio(pri, n),
        joint_accuracy=ratio(joint, n),
        hit_at_2=ratio(hits, n)
        if n and rows[0]["algorithm"] == "base"
        else ratio(0, 0),
        schema_validity=ratio(valid, calls),
        synthetic_schema=bool(n and rows[0]["provider"] == "mock"),
        fallback_rate=ratio(fallback, n),
        error_fallback_rate=ratio(errors, n),
        latency_ms=dict(
            count=n,
            median=median(times) if n else None,
            maximum=max(times, default=None),
        ),
        provider_calls=calls,
        confusion_matrix=matrix,
        f1=f1 if n else None,
        macro_f1=sum(f1.values()) / len(f1) if n else None,
    )
