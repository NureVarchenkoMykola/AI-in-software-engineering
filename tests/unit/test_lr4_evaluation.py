import json

import pytest

from app.ai.adapter import MockLLM
from scripts import evaluate_triage as ev
from scripts import lr4_freeze as freeze
from scripts.lr4_security import SYNTHETIC


@pytest.mark.parametrize("algorithm", ["base", "agent"])
@pytest.mark.parametrize("provider", ["disabled", "mock"])
def test_isolation(monkeypatch, algorithm, provider):
    prompts = []
    original = MockLLM.generate

    def capture(self, prompt):
        prompts.append(prompt)
        return original(self, prompt)

    monkeypatch.setattr(MockLLM, "generate", capture)
    rows = [
        SYNTHETIC,
        dict(
            SYNTHETIC,
            id="marker-42",
            expected_category="account",
            expected_priority="high",
        ),
    ]
    a, b = ev.evaluate(rows, "dev", algorithm, provider, "check")
    for key in (
        "predicted_category",
        "predicted_priority",
        "summary",
        "selected_card_ids",
        "retrieved_card_ids",
        "actions",
        "provider_calls",
    ):
        assert a[key] == b[key]
    if provider == "mock":
        assert len(prompts) == 2 and prompts[0] == prompts[1]
        assert all(
            k not in prompts[0]
            for k in ("marker-42", "expected_category", "expected_priority")
        )
    else:
        assert not prompts
    if algorithm == "base":
        assert a["selected_card_ids"]


def test_production_boundary():
    for path in (freeze.ROOT / "app").rglob("*.py"):
        text = path.read_text(encoding="utf-8")
        for marker in (
            "triage-test",
            "triage-dev",
            "TRI-",
            "expected_category",
            "expected_priority",
            "scripts.lr4",
            "evaluate_triage",
        ):
            assert marker not in text


def test_scripted_pairs():
    rows = [dict(SYNTHETIC, id=key) for key in ev.SCENARIOS]
    records = ev.evaluate(rows, "pairs", "base", "mock", "pair")
    assert len(records) == 4
    assert [r["provider_calls"] for r in records] == [1, 1, 1, 2]
    assert records[-1]["actions"] == ["lookup_card", "finish"]
    assert records[1]["actions"] == ["finish"]
    assert records[-1]["attempts"][1]["card_ids"] == ["C-ACCOUNT"]
    assert "права доступу" in records[-1]["card_phrase"] == records[-2]["card_phrase"]
    assert all(
        r["raw_valid"] and r["summary"] and not r["fallback_used"] for r in records
    )


@pytest.mark.parametrize("dataset", ["test", "pairs", "security"])
def test_gate(tmp_path, dataset):
    with pytest.raises(ValueError, match="freeze-ref"):
        ev.main(
            [
                "--dataset",
                dataset,
                "--provider",
                "mock",
                "--run-id",
                "blocked",
                "--output-dir",
                str(tmp_path),
            ]
        )
    assert not list(tmp_path.iterdir())


def test_manifest(tmp_path, monkeypatch):
    path = tmp_path / "manifest.json"
    monkeypatch.setattr(freeze, "MANIFEST", path)
    monkeypatch.setattr(freeze, "ROOT", tmp_path)
    for name in freeze.INPUTS:
        file = tmp_path / name
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(b"fixture")

    def fake(*args):
        return {"show": b"fixture", "status": b"", "rev-parse": b"sha"}[args[0]]

    monkeypatch.setattr(freeze, "git", fake)
    data = freeze.current(freeze.TAG)
    path.write_text(
        json.dumps(dict(data, created_utc="2026-01-01T00:00:00Z")), encoding="utf-8"
    )
    assert freeze.verify(freeze.TAG) == "sha"
    for name in freeze.INPUTS:
        file = tmp_path / name
        file.write_bytes(b"changed")
        with pytest.raises(ValueError, match="bytes"):
            freeze.verify(freeze.TAG)
        file.write_bytes(b"fixture")
    monkeypatch.setattr(freeze, "BASE_VERSION", "changed")
    with pytest.raises(ValueError, match="mismatch"):
        freeze.verify(freeze.TAG)


def test_artifact(tmp_path):
    args = ["--dataset", "dev", "--run-id", "check", "--output-dir", str(tmp_path)]
    ev.main(args)
    raw = (tmp_path / "check/results.json").read_bytes()
    assert b"\r" not in raw and len(json.loads(raw)["records"]) == 4
    with pytest.raises(FileExistsError):
        ev.main(args)
    with pytest.raises(ValueError, match="Duplicate"):
        ev.evaluate([SYNTHETIC] * 2, "dev", "base", "disabled", "check")
