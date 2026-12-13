from collections import Counter
from datetime import UTC, datetime
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from time import perf_counter


ROOT = Path(__file__).resolve().parent
REPORT = ROOT / "evidence"
PYTHON = sys.executable
R0 = "26bb87039ccc0529627d6f0fb502fd52b35c148c"
T1 = "cdc855d527b829d3e01126769b393fabdd6f7daa"
MUTATION = "e78ad111efa7b0da25943999c96e7a61795c6244"
PROTECTED = "app/services/profile.py"
EXPECTED = {
    "r0_app": "593c7eb31d8de32b0cc14677112a3d8814f166cb",
    "mutation_app": "20ebfbd91bcc05b4c295092cea8b325dff7de89f",
    "t0": "c7d728937eb8cb06abe3ffb03a7c692b6775c654",
    "t1": "468be5ca1035c9b2e80e5bcedcf259b35ffc42fd",
}
ENVIRONMENT = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
for name in ("PYTHONPATH", "PYTEST_ADDOPTS", "PYTEST_PLUGINS"):
    ENVIRONMENT.pop(name, None)

T0_NODE = "tests/api/test_profile.py::test_initial_profile_patch_omission_and_clear"
AI01_NODE = "tests/api/test_profile.py::test_rejected_phone_only_patch_preserves_initial_profile"
HUM04_NODE = (
    "tests/api/test_applications.py::test_rejected_profile_patch_does_not_prevent_application_draft_creation"
)


def read_git(cwd, *arguments):
    return subprocess.check_output(["git", *arguments], cwd=cwd, text=True).strip()


def write_json(path, payload):
    with path.open("x", encoding="utf-8", newline="\n") as out:
        json.dump(payload, out, indent=2, ensure_ascii=False)
        out.write("\n")


def environment_check():
    lock = ROOT / "r0-t1" / "requirements-lr3-lock.txt"
    checksum = sha256(lock.read_bytes()).hexdigest()
    assert checksum == "c5b31b1f597d3e294294a8c659fcffd523e06709b81a2ee8217b4e199ec0064d"
    pip_environment = dict(ENVIRONMENT, PYTHONPATH=str(Path(sys.argv[1]).resolve()), PIP_NO_CACHE_DIR="1")

    def pip(*arguments):
        return subprocess.check_output([PYTHON, "-m", "pip", *arguments], env=pip_environment, text=True)

    def pinned(source):
        return {re.sub(r"[-_.]+", "-", name).lower(): version for name, version in
                (line.split("==") for line in source.splitlines() if line.strip())}

    runtime = subprocess.check_output([PYTHON, "-c", (
        "import platform, sqlite3, sys; assert sys.version_info[:2] == (3, 14); "
        "print(sys.executable, sys.version, sqlite3.sqlite_version, platform.platform(), platform.machine(), sep='\\n')"
    )], text=True, env=ENVIRONMENT)
    freeze = pip("freeze")
    assert len(pinned(freeze)) == 39 and pinned(freeze) == pinned(lock.read_text())
    with (REPORT / "environment.log").open("x", encoding="utf-8", newline="\n") as out:
        out.write(runtime)
        out.write(pip("--version"))
        out.write(pip("check"))
        out.write(f"Lock SHA-256: {checksum}\nInstalled lock packages: 39/39\n")
        out.write(freeze)


def execute(label, name, app_commit, tests_commit, args):
    cwd = ROOT / name
    app_tree = read_git(cwd, "rev-parse", f"{app_commit}:app")
    tests_tree = read_git(cwd, "rev-parse", f"{tests_commit}:tests")
    assert app_tree == EXPECTED["r0_app" if app_commit == R0 else "mutation_app"]
    assert tests_tree == EXPECTED["t0" if tests_commit == R0 else "t1"]
    for commit, paths in ((app_commit, ("app",)), (tests_commit, ("tests", "pyproject.toml", "requirements-lock.txt"))):
        subprocess.run(["git", "diff", "--exit-code", commit, "--", *paths], cwd=cwd, check=True)
    origin = subprocess.check_output([PYTHON, "-c", "import app.services.profile as p; print(p.__file__)"],
                                     cwd=cwd, env=ENVIRONMENT, text=True).strip()
    assert Path(origin).resolve() == (cwd / PROTECTED).resolve()
    print(f"START {label}", flush=True)
    command = [PYTHON, *args]
    started = datetime.now(UTC).isoformat()
    before = perf_counter()
    with (REPORT / f"{label}.stdout.log").open("xb") as raw, (REPORT / f"{label}.stderr.log").open("xb") as errors:
        code = subprocess.run(command, cwd=cwd, env=ENVIRONMENT, stdout=raw, stderr=errors).returncode
    elapsed = round(perf_counter() - before, 3)
    result = {
        "label": label, "command": command, "cwd": str(cwd), "profile_module_import": origin,
        "started_utc": started, "wall_seconds": elapsed, "exit_code": code,
        "app_source": app_commit, "app_tree": app_tree, "tests_source": tests_commit, "tests_tree": tests_tree,
    }
    write_json(REPORT / f"{label}.metadata.json", result)
    print(f"DONE  {label}: exit {code}, {elapsed:.3f}s", flush=True)
    return result


def output(label):
    return (REPORT / f"{label}.stdout.log").read_text().splitlines()


def collect(name, app_commit, tests_commit, expected_count):
    label = f"{name}-collect"
    result = execute(label, name, app_commit, tests_commit, ["-m", "pytest", "--collect-only", "-q"])
    lines = output(label)
    nodes = [line for line in lines if re.match(r"^tests/[^:]+\.py::", line)]
    assert result["exit_code"] == 0, label
    assert len(nodes) == len(set(nodes)) == expected_count, (label, len(nodes))
    assert any(line.startswith(f"{expected_count} tests collected") for line in lines)
    return nodes


def regression(name, app_commit, tests_commit, collected):
    result = execute(name, name, app_commit, tests_commit, ["-m", "pytest", "-q"])
    lines = output(name)
    summary = next(line for line in reversed(lines) if re.search(r"\bin \d+(?:\.\d+)?s\b", line))
    counts = Counter({kind.rstrip("s"): int(n) for n, kind in re.findall(
        r"(\d+) (passed|failed|skipped|errors?|warnings?|xfailed|xpassed)\b", summary
    )})
    result.update({field: counts[field] for field in ("passed", "failed", "error", "skipped", "warning")})
    result["pytest_seconds"] = float(re.search(r"\bin (\d+(?:\.\d+)?)s\b", summary)[1])
    result["collected"] = collected
    result["summary"] = summary
    result["failed_nodes"] = [match[1] for line in lines if (match := re.match(r"^FAILED (tests/\S+)", line))]
    assert result["passed"] + result["failed"] + result["skipped"] == collected and result["error"] == 0, result
    assert result["exit_code"] == (1 if result["failed"] else 0), result
    assert len(result["failed_nodes"]) == result["failed"], result
    return result


def main():
    environment_check()
    for name, revision, mode in (("r0", R0, "r0"), ("mutation", MUTATION, "mutation")):
        result = execute(f"control-{mode}", name, revision, R0, [str(ROOT / "control.py"), mode])
        assert result["exit_code"] == 0, result

    cases = (("r0", R0, R0, 328), ("r0-t1", R0, T1, 354),
             ("mutation", MUTATION, R0, 328), ("mutation-t1", MUTATION, T1, 354))
    collected = {name: collect(name, app, tests, count) for name, app, tests, count in cases}
    for control, mutant in (("r0", "mutation"), ("r0-t1", "mutation-t1")):
        assert collected[control] == collected[mutant], (control, mutant)
    write_json(REPORT / "collection-comparison.json", {
        "t0": {"count": 328, "identical_full_ordered_node_ids": True},
        "t1": {"count": 354, "identical_full_ordered_node_ids": True},
    })

    results = []
    for name, app, tests, count in cases:
        result = regression(name, app, tests, count)
        if app == R0:
            assert result["exit_code"] == 0 and result["passed"] == count, result
        results.append(result)
    write_json(REPORT / "matrix.json", results)

    for label, name, revision in (("target-r0", "r0-t1", R0), ("target-mutation", "mutation-t1", MUTATION)):
        result = execute(label, name, revision, T1, ["-m", "pytest", "-vv", T0_NODE, AI01_NODE, HUM04_NODE])
        assert result["exit_code"] in (0, 1)


if __name__ == "__main__":
    main()
