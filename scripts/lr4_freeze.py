"""Prepare once after team review and tagging. Verify before any control run."""

import hashlib
import json
import platform
import shutil
import sqlite3
import subprocess
from datetime import UTC, datetime
from importlib.metadata import distributions
from pathlib import Path

from app.ai.prompts import AGENT_VERSION, BASE_VERSION

ROOT = Path(__file__).resolve().parents[1]
TAG = "lab04-pre-evaluation"
MANIFEST = ROOT / "reports/lr4/pre-evaluation.json"
INPUTS = (
    "data/triage-dev.jsonl",
    "data/triage-test.jsonl",
    "app/ai/rules.py",
    "data/category_cards.json",
    "app/ai/prompts.py",
)
COMMANDS = [
    f"python -m scripts.evaluate_triage --dataset {name} --provider {mode} --run-id initial-{name} --freeze-ref {TAG}"
    for name, mode in (("test", "disabled"), ("pairs", "mock"), ("security", "mock"))
]


def git(*args):
    executable = shutil.which("git")
    if not executable:
        raise RuntimeError("Git required")
    return subprocess.check_output([executable, *args], cwd=ROOT)


def current(ref):
    if ref != TAG:
        raise ValueError(f"Requires --freeze-ref {TAG}")
    sha = git("rev-parse", "--verify", f"refs/tags/{TAG}^{{commit}}").decode().strip()
    if sha != git("rev-parse", "HEAD").decode().strip() or git(
        "status",
        "--porcelain",
        "--untracked-files=all",
        "--",
        "app",
        "tests",
        "scripts",
        "data",
        "requirements-lr3-lock.txt",
        "pyproject.toml",
    ):
        raise ValueError("Use a clean checkout of the frozen commit")
    hashes = {}
    for path in INPUTS:
        data = (ROOT / path).read_bytes()
        if data != git("show", f"{sha}:{path}"):
            raise ValueError(f"Frozen bytes differ: {path} (checkout with LF)")
        hashes[path] = hashlib.sha256(data).hexdigest()
    return dict(
        tag=TAG,
        commit=sha,
        trees={
            p: git("rev-parse", f"{sha}:{p}").decode().strip()
            for p in ("app", "tests", "scripts", "data")
        },
        sha256=hashes,
        prompts=[BASE_VERSION, AGENT_VERSION],
        python=platform.python_version(),
        sqlite=sqlite3.sqlite_version,
        dependencies={d.name: d.version for d in distributions()},
        provider={"disabled": 0, "mock": {"base": 1, "agent": 2}, "external": False},
        scope={
            "test": "20 open teaching cases, base/disabled",
            "pairs": "two scripted base and agent comparisons",
            "security": "one control and four scripted API variants",
            "limitations": "No blind holdout, external LLM or human summary scores",
        },
        commands=COMMANDS,
    )


def verify(ref):
    actual = current(ref)
    frozen = json.loads(MANIFEST.read_text(encoding="utf-8"))
    datetime.fromisoformat(frozen.pop("created_utc"))
    if actual != frozen:
        raise ValueError("Manifest mismatch")
    return actual["commit"]


if __name__ == "__main__":
    manifest = current(TAG)
    manifest["created_utc"] = datetime.now(UTC).isoformat()
    with MANIFEST.open("x", encoding="utf-8", newline="\n") as out:
        json.dump(manifest, out, indent=2, sort_keys=True)
        out.write("\n")
