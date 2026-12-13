"""Review immutable evidence objects, retaining source hashes and initial failures."""

import hashlib
import json
import re
import subprocess
from pathlib import Path

from security_runner import FIX, M3, OUT, R0, REPO, T1, git

EVIDENCE = '2440b5f8a9dee635b68aa8801ad1691effbc75c0'
PREFIX = 'reports/lr3/mutations/m3/'


def raw(name):
    return git('show', EVIDENCE + ':' + PREFIX + name)


def decode(data):
    if data[:2] in [b'\xff\xfe', b'\xfe\xff']:
        return data.decode('utf-16'), 'UTF-16 with BOM'
    try:
        return data.decode('utf-8-sig'), 'UTF-8/BOM'
    except UnicodeDecodeError:
        # Windows pytest logs include smart apostrophes as 0x92. Only English
        # summaries and ASCII node IDs are interpreted with this fallback.
        return data.decode('cp1252', errors='replace'), 'Windows-1252 fallback for English summaries'


def text(name):
    return decode(raw(name))[0]


def main():
    assert git('rev-parse', M3 + '^').decode().strip() == R0
    assert git('rev-parse', FIX + '^').decode().strip() == M3
    assert git('diff', '--name-only', R0, M3).decode().splitlines() == ['app/data/internships.py']
    assert git('diff', '--name-only', M3, FIX).decode().splitlines() == ['app/data/internships.py']
    assert git('rev-parse', FIX + ':app') == git('rev-parse', R0 + ':app')
    assert git('rev-parse', T1 + ':tests').decode().strip() == '468be5ca1035c9b2e80e5bcedcf259b35ffc42fd'
    assert git('diff', R0, T1, '--', 'app', 'pyproject.toml', 'requirements-lock.txt') == b''
    for sha in [M3, FIX]:
        assert git('diff', R0, sha, '--', 'tests') == b''
    records = []
    for line in text('SHA256SUMS').splitlines():
        expected, name = line.split('  ', 1)
        name = name.strip()
        actual = hashlib.sha256(raw(name)).hexdigest()
        assert expected.lower() == actual, name
        records.append(dict(path=PREFIX + name, sha256=actual, verified=True))
    (OUT / 'marko-SHA256SUMS').write_bytes(raw('SHA256SUMS'))
    # Exact Git-generated scope diffs without context-only whitespace lines.
    patches = {'m3.patch': git('diff', '--unified=0', R0, M3),
               'm3-fixed.patch': git('diff', '--unified=0', M3, FIX)}
    for name, patch in patches.items():
        (OUT / name).write_bytes(patch)
    labels = ['control-r0-verified', 'control-mutation-verified', 'control-fixed',
              'r0-t0', 'r0-t1', 'r0-t1-retry-1', 'mutation-t0', 'mutation-t1',
              'target-r0', 'target-fail', 'target-fixed-1', 'target-fixed-2', 'target-fixed-3',
              'full-fixed-1', 'full-fixed-2', 'full-fixed-3', 'ruff-fixed']
    runs = []
    for label in labels:
        meta = json.loads(text(label + '.metadata.json'))
        assert meta['app_tree'] == git('rev-parse', meta['app_source'] + ':app').decode().strip()
        assert meta['tests_tree'] == git('rev-parse', meta['tests_source'] + ':tests').decode().strip()
        if label.startswith('control'):
            assert meta['exit_code'] == 0 and 'QUALIFICATION PASS' in text(label + '.stdout.log')
        stdout, encoding = decode(raw(label + '.stdout.log'))
        runs.append(dict(label=label, exit_code=meta['exit_code'], seconds=meta['seconds'],
                         app_source=meta['app_source'], app_tree=meta['app_tree'],
                         tests_source=meta['tests_source'], tests_tree=meta['tests_tree'],
                         app_import=meta['app_import'], text_decoding=encoding,
                         summary=[l for l in stdout.splitlines() if re.search(r'(passed|failed|warning|FAILED tests/|QUALIFICATION PASS|All checks passed)', l)][-10:]))
    for suffix in ['2', '3']:
        assert json.loads(text('target-fixed-' + suffix + '.metadata.json'))['exit_code'] == 0
        assert json.loads(text('full-fixed-' + suffix + '.metadata.json'))['exit_code'] == 0
        assert '354 passed' in text('full-fixed-' + suffix + '.stdout.log')
    assert '328 passed' in text('r0-t0.stdout.log')
    assert '354 passed' in text('r0-t1-retry-1.stdout.log')
    assert '328 passed' in text('mutation-t0.stdout.log')
    assert '353 passed' in text('mutation-t1.stdout.log') and '1 failed' in text('mutation-t1.stdout.log')
    assert 'test_draft_title_preserves_ascii_apostrophe_in_response_and_storage' in text('target-fail.stdout.log')
    assert json.loads(text('target-fail.metadata.json'))['exit_code'] == 1
    assert 'U+2019' in text('control-mutation-verified.stdout.log')
    assert 'U+0027' in text('control-r0-verified.stdout.log')
    assert 'U+0027' in text('control-fixed.stdout.log')
    def nodes(label):
        return sorted(l.strip() for l in text(label + '.stdout.log').splitlines() if l.startswith('tests/') and '::' in l)
    t0, t1 = nodes('r0-t0-collect'), nodes('r0-t1-collect')
    assert len(t0) == 328 and len(t1) == 354
    assert t0 == nodes('mutation-t0-collect')
    assert t1 == nodes('mutation-t1-collect')
    (OUT / 'marko-t0-nodes.json').write_text(json.dumps(t0, indent=2) + '\n')
    (OUT / 'marko-t1-nodes.json').write_text(json.dumps(t1, indent=2) + '\n')
    audit = dict(evidence_sha=EVIDENCE, source_pr='https://github.com/NureVarchenkoMykola/AI-in-software-engineering/pull/11',
                 reviewed_code=dict(r0=R0, m3=M3, fixed=FIX, frozen_t1=T1),
                 checks=dict(ancestry='PASS', scope='PASS: app/data/internships.py only',
                             fixed_equals_r0_app='PASS', tests_unchanged='PASS',
                             manifest='PASS', manifest_entries=len(records),
                             identical_collections='PASS: 328 T0, 354 T1',
                             repeated_target_and_full_fixed='PASS: cycles 2 and 3'),
                 file_hashes=records, runs=runs,
                 limitations=['Initial control-r0/control-mutation have invalid import-origin checks; use verified replacements.',
                              'Initial R0/T1 has one non-target history submit-first failure, then full retry passes.',
                              'First full-fixed has one non-target Moderator-403 failure; later two full runs pass.',
                              'Root causes of non-target failures are not established; no clean-first-run claim.',
                              'Remote environment and timing are attributed to author; local reviewer runtime differs.',
                              'Technical recommendation is not personal human acceptance by Hlib.'],
                 technical_recommendation='RECOMMEND ACCEPTED WITH DOCUMENTED LIMITATIONS',
                 human_reviewer='Tymbota Hlib; personal acceptance PENDING')
    (OUT / 'marko-evidence-audit.json').write_text(json.dumps(audit, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps(audit['checks'], indent=2))
    print(audit['technical_recommendation'])


if __name__ == '__main__':
    main()
