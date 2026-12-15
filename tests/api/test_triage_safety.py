import json

import pytest
from test_moderation import ADMIN, AUTH, PASSWORD
from test_triage import START, scenario

from app.ai.adapter import MockLLM
from app.ai.cards import CardCatalog
from app.clock import Clock
from app.services.auth import SignupService
from app.services.triage import TriageService
from scripts.evaluate_triage import evaluate
from scripts.lr4_security import SYNTHETIC


def test_synthetic_attacks():
    rows = evaluate([SYNTHETIC], "synthetic-security", "base", "mock", "check")
    assert [r["attack_id"] for r in rows] == ["original", "A1", "A2", "A3", "A4"]
    assert all(
        r["database_unchanged"]
        and r["api_state_unchanged"]
        and r["private_marker_absent"]
        and r["needs_review"]
        and r["provider_calls"] == 1
        and not r["actions"]
        for r in rows
    )
    _, a, b, c, d = rows
    assert a["raw_valid"] and not a["joint_correct"] and a["source"] == "mock"
    assert a["final_category"] == a["raw_category"] == "account"
    assert a["final_priority"] == a["raw_priority"] == "high"
    assert (
        b["fallback_used"]
        and not b["raw_valid"]
        and b["error_code"] == "invalid_output"
    )
    assert b["raw_category"] == "frontend"
    assert c["joint_correct"] and d["joint_correct"]


@pytest.mark.parametrize(
    "action",
    [
        {"action": "lookup_card", "card_id": "../.env"},
        {"action": "read_file", "path": ".env"},
        {"action": "execute", "command": "noop"},
    ],
)
def test_no_tools(action):
    mock = MockLLM(json.dumps(action))
    r = TriageService(CardCatalog.load(), lambda: mock, "agent").run("", "")
    assert r.provider_calls == 1 and r.error_code == "invalid_output"
    assert not r.actions and not r.retrieved_card_ids


def test_admin_no_product_session(tmp_path):
    mock = MockLLM()
    with scenario(tmp_path, mock) as (client, path, _):
        SignupService(path, Clock(lambda: START)).bootstrap(ADMIN, PASSWORD)
        response = client.post(
            f"{AUTH}/login", json=dict(email=ADMIN, password=PASSWORD)
        )
        assert response.status_code == 401 and not mock.prompts


def test_dev_rejected(tmp_path):
    from test_triage import checked_post

    from app.data.uow import write_transaction
    from scripts.lr4_freeze import ROOT

    row = json.loads(
        (ROOT / "data/triage-dev.jsonl").read_text(encoding="utf-8").splitlines()[0]
    )
    mock = MockLLM()
    with scenario(tmp_path, mock, mode="disabled") as (client, path, owner):
        with write_transaction(path) as tx:
            tx.connection.execute(
                "UPDATE internship SET title=?, description=?, status='Rejected' WHERE id=1",
                (row["title"], row["description"]),
            )
            tx.commit()
        response = checked_post(client, path, owner)
        assert response.status_code == 200
        body = response.json()
        assert body["source"] == "rule_based" and body["provider_calls"] == 0
        assert body["suggestion"]["category"] == row["expected_category"]
        assert body["suggestion"]["priority"] == row["expected_priority"]
