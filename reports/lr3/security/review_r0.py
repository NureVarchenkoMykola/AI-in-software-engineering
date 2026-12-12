"""Bounded review of historical Bandit evidence; no app imports or mutations."""

import __future__
import ast
import hashlib
import json
import platform
import re
import sqlite3
import subprocess
import sys
import types
from pathlib import Path

REPO = Path('/Users/cheburash/.codex/worktrees/hlib-security-r0/AI-in-software-engineering')
OUT = Path(__file__).parent
R0 = '26bb87039ccc0529627d6f0fb502fd52b35c148c'
DOC = '5e8e18ac1d816c4aa94f0266d405e2dbdb0bed9f'


def git(*args):
    return subprocess.check_output(['git', '-C', str(REPO), *args])


def source(path):
    return git('show', f'{R0}:{path}').decode()


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def check(condition, message):
    if not condition:
        raise RuntimeError(message)


def main():
    check(git('rev-parse', f'{R0}:app').decode().strip() ==
          '593c7eb31d8de32b0cc14677112a3d8814f166cb', 'R0 app tree mismatch')
    hashes = {}
    for line in git('show', f'{DOC}:reports/lr3/baseline-sha256.txt').decode('utf-8-sig').splitlines():
        h, name = line.split('  ', 1)
        hashes[name] = h
    inputs = {}
    for name in ['bandit-r0.json', 'bandit-r0.log', 'baseline-metadata.txt', 'baseline-sha256.txt']:
        raw = git('show', f'{DOC}:reports/lr3/{name}')
        if name in hashes:
            check(digest(raw) == hashes[name], f'Historical hash mismatch: {name}')
        (OUT / name).write_bytes(raw)
        inputs[name] = digest(raw)
    raw = (OUT / 'bandit-r0.json').read_bytes()
    report = json.loads(raw)
    check(report['errors'] == [], 'Bandit scan errors')
    findings = report['results']
    check([(x['test_id'], x['line_number']) for x in findings] ==
          [('B608', 54), ('B608', 65), ('B101', 151)], 'Unexpected findings')
    for finding in findings:
        path = finding['filename'].replace('\\', '/')
        lines = source(path).splitlines()
        for line in finding['code'].splitlines():
            m = re.match(r'^(\d+) (.*)$', line)
            check(m is not None, 'Unexpected code snippet format')
            check(lines[int(m[1]) - 1] == m[2], 'Report snippet differs from R0')

    app_source = source('app/data/applications.py')
    module = ast.parse(app_source)
    assignments = [n for n in module.body if isinstance(n, ast.Assign) and
                   any(isinstance(x, ast.Name) and x.id == '_CANDIDATE_FIELDS' for x in n.targets)]
    check(len(assignments) == 1 and isinstance(assignments[0].value, ast.Constant)
          and isinstance(assignments[0].value.value, str), 'Column list is not a literal')
    names = {'list_candidate_profiles', 'find_candidate'}
    funcs = [n for n in module.body if isinstance(n, ast.FunctionDef) and n.name in names]
    check(len(funcs) == 2, 'Missing repository functions')
    interpolation = []
    for fn in funcs:
        for n in ast.walk(fn):
            if isinstance(n, ast.FormattedValue):
                check(isinstance(n.value, ast.Name) and n.value.id == '_CANDIDATE_FIELDS',
                      'User-dependent SQL interpolation')
                interpolation.append(fn.name)
    check(len(interpolation) == 2, 'Unexpected interpolations')
    uses = git('grep', '-n', '_CANDIDATE_FIELDS', R0, '--', 'app').decode().splitlines()
    check(len(uses) == 3, 'Unexpected column-list references')
    # Execute only the reviewed literal assignment and two repository lookups.
    # No app module is imported; no service, authentication or mutation is run.
    subset = ast.Module(body=assignments + funcs, type_ignores=[])
    env = {'Connection': sqlite3.Connection, 'Row': sqlite3.Row}
    # Postpone annotations only, allowing this stdlib-only review on host Python.
    # SQL bodies and parameter tuples remain the exact reviewed R0 AST nodes.
    exec(compile(subset, 'R0:app/data/applications.py:selected', 'exec',
                 flags=__future__.annotations.compiler_flag), env)
    db = sqlite3.connect(':memory:')
    db.row_factory = sqlite3.Row
    db.executescript('''
        CREATE TABLE student_profile(student_id INTEGER, full_name TEXT,
          skills TEXT, interests TEXT, contact_email TEXT, phone_number TEXT);
        CREATE TABLE application(id INTEGER, student_id INTEGER, internship_id INTEGER,
          reference TEXT, status TEXT);
        INSERT INTO student_profile VALUES(1,'Synthetic One','[]','[]',NULL,NULL);
        INSERT INTO student_profile VALUES(2,'Synthetic Two','[]','[]',NULL,NULL);
        INSERT INTO application VALUES(1,1,101,'APP-000001','Submitted');
        INSERT INTO application VALUES(2,2,202,'APP-000002','Submitted');
        INSERT INTO application VALUES(3,1,101,'APP-000003','Draft');
    ''')

    class Recorder:
        def __init__(self):
            self.calls = []

        def execute(self, query, parameters):
            self.calls.append((query, parameters))
            return db.execute(query, parameters)

    rec = Recorder()
    list_fn, find_fn = env['list_candidate_profiles'], env['find_candidate']
    before = '\n'.join(db.iterdump())
    normal = list_fn(rec, 101)
    check([x['application_reference'] for x in normal] == ['APP-000001'], 'Positive list control')
    normal_query = rec.calls[-1][0]
    payload_id = '101 OR 1=1 --'
    check(list_fn(rec, payload_id) == [], 'Internship value changed query semantics')
    check(rec.calls[-1] == (normal_query, (payload_id,)), 'Query or parameter tuple changed')
    check(find_fn(rec, 101, 'APP-000001')['application_id'] == 1, 'Positive detail control')
    normal_query = rec.calls[-1][0]
    payload_ref = "APP-000001' OR 1=1 --"
    check(find_fn(rec, 101, payload_ref) is None, 'Reference changed query semantics')
    check(rec.calls[-1] == (normal_query, (101, payload_ref)), 'Reference was not bound')
    check(find_fn(rec, 202, 'APP-000001') is None, 'Internship scope missing')
    check('\n'.join(db.iterdump()) == before, 'Lookup modified synthetic DB')
    db.close()

    auth_source = source('app/services/auth.py')

    def signup_code(optimize):
        code = compile(auth_source, 'R0:app/services/auth.py', 'exec', optimize=optimize)
        cls = next(x for x in code.co_consts if isinstance(x, types.CodeType) and x.co_name == 'SignupService')
        return next(x for x in cls.co_consts if isinstance(x, types.CodeType) and x.co_name == 'signup')

    import dis
    plain = [x.opname for x in dis.get_instructions(signup_code(0))]
    optimized = [x.opname for x in dis.get_instructions(signup_code(1))]
    check('LOAD_ASSERTION_ERROR' in plain and 'LOAD_ASSERTION_ERROR' not in optimized,
          'Optimization check inconclusive')
    files = ['app/data/applications.py', 'app/services/auth.py', 'app/api/auth.py',
             'app/data/accounts.py', 'app/data/db.py', 'app/data/uow.py']
    metadata = {
        'analysis_date': '2026-12-12', 'kind': 'historical-report review; no Bandit rerun',
        'r0_sha': R0, 'r0_app_tree': git('rev-parse', f'{R0}:app').decode().strip(),
        'documentation_sha': DOC, 'historical_input_sha256': inputs,
        'instruction_sha256': digest(git('show', f'{DOC}:docs/lr3-mutation-execution.md')),
        'source_blob_ids': {p: git('rev-parse', f'{R0}:{p}').decode().strip() for p in files},
        'analysis_runtime': {'python': sys.version, 'sqlite': sqlite3.sqlite_version,
                             'platform': platform.platform(), 'machine': platform.machine(),
                             'annotation_mode': 'postponed for extracted lookups only'},
        'historical_scan': {'bandit': '1.9.4', 'python': '3.14.5', 'sqlite': '3.50.4',
                            'exit_code': 1, 'generated_at': report['generated_at'],
                            'scan_errors': report['errors'], 'totals': report['metrics']['_totals']},
        'controls': {'report_hashes': 'PASS', 'snippet_matches_exact_r0': 'PASS',
                     'literal_column_list_and_scoped_references': 'PASS',
                     'parameter_binding_in_memory_sqlite': 'PASS',
                     'positive_controls_and_no_database_change': 'PASS',
                     'assert_removed_in_optimized_compilation': 'PASS'},
        'not_run': ['Bandit', 'Ruff', 'pytest', 'HTTP signup', 'full app under -O',
                    'mutation qualification', 'M3 comparison', 'M3-fixed comparison'],
    }
    (OUT / 'r0-review-metadata.json').write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps(metadata['controls'], indent=2))
    print('Historical findings: 3; errors: 0. No application source changed or imported.')


if __name__ == '__main__':
    main()
