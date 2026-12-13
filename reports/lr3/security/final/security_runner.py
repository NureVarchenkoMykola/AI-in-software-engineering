"""Sequential security evidence runner; never changes app or tests."""

import hashlib
import json
import os
import platform
import re
import sqlite3
import subprocess
import sys
import time
from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'evidence'
REPO = Path('/Users/cheburash/.codex/worktrees/security-final/AI-in-software-engineering')
WORKTREES = Path('/Users/cheburash/.codex/worktrees')
R0 = '26bb87039ccc0529627d6f0fb502fd52b35c148c'
T1 = 'cdc855d527b829d3e01126769b393fabdd6f7daa'
M3 = '4731481284e323f5205e251ccfc81af618f7c5b2'
FIX = 'ab464ddb922145d7b4b2a8bcebd2acb173d0d0a2'
LOCK_HASH = 'c5b31b1f597d3e294294a8c659fcffd523e06709b81a2ee8217b4e199ec0064d'


def git(*args, cwd=REPO):
    return subprocess.check_output(['git', '-C', str(cwd), *args])


def checkout(label):
    return WORKTREES / ('security-final-' + label) / 'AI-in-software-engineering'


def save_environment():
    lock = (REPO / 'requirements-lr3-lock.txt').read_bytes()
    assert hashlib.sha256(lock).hexdigest() == LOCK_HASH
    installed = subprocess.check_output([sys.executable, '-m', 'pip', 'freeze'], text=True)
    normalize = lambda s: sorted(x.strip().lower().replace('_', '-') for x in s.splitlines() if x.strip())
    assert normalize(lock.decode()) == normalize(installed), 'Locked package mismatch'
    assert len(installed.splitlines()) == 39
    assert sys.version_info[:2] == (3, 14)
    check = subprocess.check_output([sys.executable, '-m', 'pip', 'check'], text=True)
    pip = subprocess.check_output([sys.executable, '-m', 'pip', '--version'], text=True)
    db = sqlite3.connect(':memory:')
    assert db.execute("SELECT json_valid('[]')").fetchone()[0] == 1
    db.execute('CREATE TABLE runtime_check(x INTEGER, y INTEGER GENERATED ALWAYS AS (x+1)) STRICT')
    db.execute('CREATE UNIQUE INDEX runtime_check_partial ON runtime_check(x) WHERE x>0')
    db.close()
    details = dict(python=sys.version, executable=sys.executable, sqlite=sqlite3.sqlite_version,
                   platform=platform.platform(), machine=platform.machine(), pip=pip.strip(),
                   pip_check=check.strip(), lock_sha256=LOCK_HASH, locked_count=39,
                   packages={p:version(p) for p in ['bandit','ruff','pytest','pydantic','fastapi']},
                   sqlite_feature_check='PASS: JSON, STRICT, generated column, partial index',
                   coordinator_runtime='Python 3.14.5 / SQLite 3.50.4 / Windows AMD64',
                   difference='Same Python patch and locked packages; different OS/architecture/SQLite; no cross-host timing comparison.')
    (OUT / 'environment.json').write_text(json.dumps(details, indent=2) + '\n')
    (OUT / 'environment.log').write_text(json.dumps(details, indent=2) + '\n' + installed + check)
    print('Environment: 39/39 lock packages; pip check PASS;', sys.version.split()[0], sqlite3.sqlite_version, flush=True)


def run(label, location, app_sha, test_sha, args, expected=0):
    cwd = checkout(location)
    for path, sha in [('app', app_sha), ('tests', test_sha)]:
        subprocess.run(['git', '-C', str(cwd), 'diff', '--exit-code', sha, '--', path], check=True, stdout=subprocess.PIPE)
        assert not git('ls-files', '--others', '--exclude-standard', '--', path, cwd=cwd).strip()
    env = os.environ.copy()
    env.pop('PYTHONPATH', None)
    env.pop('PYTHONHOME', None)
    env['PYTHONDONTWRITEBYTECODE'] = '1'
    # Keep tool cache outside immutable source checkouts.
    env['RUFF_CACHE_DIR'] = str(ROOT / 'tool-cache' / 'ruff')
    origin = subprocess.check_output([sys.executable, '-B', '-c', 'import app.main; print(app.main.__file__)'], cwd=cwd, env=env, text=True).strip()
    assert Path(origin).resolve() == (cwd / 'app/main.py').resolve()
    for suffix in ['stdout.log', 'stderr.log', 'metadata.json']:
        assert not (OUT / (label + '.' + suffix)).exists(), 'Evidence already exists: ' + label
    start = datetime.now(UTC).isoformat()
    tick = time.monotonic()
    print('START', label, flush=True)
    with (OUT / (label + '.stdout.log')).open('wb') as stdout, (OUT / (label + '.stderr.log')).open('wb') as stderr:
        result = subprocess.run([sys.executable, '-B', *args], cwd=cwd, env=env, stdout=stdout, stderr=stderr)
    elapsed = time.monotonic() - tick
    metadata = dict(label=label, executable=sys.executable, arguments=['-B', *args], cwd=str(cwd),
                    app_import=origin, started_utc=start, seconds=elapsed, exit_code=result.returncode,
                    expected_exit=expected, app_source=app_sha, tests_source=test_sha,
                    app_tree=git('rev-parse', app_sha + ':app').decode().strip(),
                    tests_tree=git('rev-parse', test_sha + ':tests').decode().strip(),
                    tool_cache_environment={'RUFF_CACHE_DIR': env['RUFF_CACHE_DIR']})
    text = (OUT / (label + '.stdout.log')).read_text(errors='replace')
    if '-m' in args and 'pytest' in args:
        metadata['summary_lines'] = [l for l in text.splitlines() if re.search(r'\b(passed|failed|collected|error|warning)\b', l) and not l.startswith('E ')][-8:]
    (OUT / (label + '.metadata.json')).write_text(json.dumps(metadata, indent=2) + '\n')
    print('END', label, 'exit', result.returncode, 'seconds', round(elapsed, 2), flush=True)
    if result.returncode != expected:
        print(text[-6500:], flush=True)
        raise SystemExit('Unexpected exit; inspect evidence before proceeding: ' + label)
    return metadata


def qualify():
    control = str(OUT / 'marko-control.py')
    for label, sha, mode in [('r0', R0, 'r0'), ('m3', M3, 'mutation'), ('m3-fixed', FIX, 'r0')]:
        run('control-' + label, label, sha, R0, [control, mode])


def baseline():
    for label, location, tests in [('r0-t0', 'r0', R0), ('r0-t1', 'frozen-t1', T1)]:
        run(label + '-collect', location, R0, tests, ['-m', 'pytest', '--collect-only', '-q'])
        text = (OUT / (label + '-collect.stdout.log')).read_text()
        nodes = [l.strip() for l in text.splitlines() if l.startswith('tests/') and '::' in l]
        assert len(nodes) == (328 if tests == R0 else 354), (label, len(nodes))
        (OUT / (label + '-nodes.json')).write_text(json.dumps(nodes, indent=2) + '\n')
        run(label, location, R0, tests, ['-m', 'pytest', '-q'])


def scans():
    for label, sha in [('r0', R0), ('m3', M3), ('m3-fixed', FIX)]:
        output = OUT / ('bandit-' + label + '.json')
        assert not output.exists()
        run('bandit-' + label, label, sha, R0, ['-m', 'bandit', '-r', 'app', '-f', 'json', '-o', str(output)], expected=1)
        assert json.loads(output.read_text())['errors'] == []
    run('ruff-frozen-t1', 'frozen-t1', R0, T1, ['-m', 'ruff', 'check', 'app', 'tests', '--select', 'E4,E7,E9,F,I'])
    # Fixed app tree equals R0 exactly; no restore or test modification is needed.
    assert git('rev-parse', FIX + ':app') == git('rev-parse', R0 + ':app')
    run('ruff-m3-fixed-t1', 'frozen-t1', FIX, T1, ['-m', 'ruff', 'check', 'app', 'tests', '--select', 'E4,E7,E9,F,I'])


if __name__ == '__main__':
    assert len(sys.argv) == 2
    {'environment': save_environment, 'qualify': qualify, 'baseline': baseline, 'scans': scans}[sys.argv[1]]()
