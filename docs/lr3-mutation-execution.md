# LR3 mutation execution

LR3-FAST-02-FINAL · Student Internship Manager · 2026-12-12

The coordinator approved the T1 freeze in LR3-FAST-04. G5 and G6 are CLOSED — ACCEPTED. Use the commit referenced by annotated tag lab03-t1-frozen as the approved T1 SHA. Mutation experiments are authorized. The matrix is NOT MEASURED. Do not merge mutation or fix branches into any application branch. Keep each experiment independent. [Approved experiment plan](lr3-experiment-plan.md) · [Candidate evidence](../reports/lr3/t1-candidate/run-metadata.json)

| Reference | SHA |
| --- | --- |
| R0 | 26bb87039ccc0529627d6f0fb502fd52b35c148c |
| R0 app tree | 593c7eb31d8de32b0cc14677112a3d8814f166cb |
| T0 tests tree | c7d728937eb8cb06abe3ffb03a7c692b6775c654 |
| Reviewed T1 candidate | 7e77ca92bb0396303d376bf01d95d2b0c2a3d398 |
| Candidate tests tree | 468be5ca1035c9b2e80e5bcedcf259b35ffc42fd |
| Skill v1 | 4fd42d5054321bf78ad4a139c9b3d6457a3c3706 |

## Environment and evidence

Use an explicit interpreter from your own controlled virtual environment. Record the full Python version, SQLite runtime, OS/architecture, pip version, locked dependency versions and lock SHA-256. David used Python 3.14.5 and SQLite 3.50.4. A different Python patch in the supported 3.14 range or a different SQLite runtime is acceptable when the local baseline and qualification pass. Record the difference. Use the same interpreter, SQLite runtime, package versions, test settings, and host for R0, mutant and fixed within one experiment. Preserve the supported SQLite features and DELETE journal mode. Run jobs sequentially on that host.

Use the 39 packages in [requirements-lr3-lock.txt](../requirements-lr3-lock.txt), SHA-256 `c5b31b1f597d3e294294a8c659fcffd523e06709b81a2ee8217b4e199ec0064d`. The locked tools include pytest 9.2.0, pytest-cov 7.1.0, coverage 7.18.0, Bandit 1.9.4 and Ruff 0.17.6. An equivalent local baseline can be reused if the evidence identifies the same R0 source/app tree, both test source SHAs and trees, interpreter, SQLite, dependencies, and commands, and shows complete clean passes with matching collections. Otherwise rerun the missing R0 baseline cells. Always run the separate qualification controls locally on R0 and the mutant. For timing and coverage comparisons use the same flags and instrumentation mode, and report differences in conditions.

Use `reports/lr3/mutations/m1/`, `reports/lr3/mutations/m2/`, `reports/lr3/mutations/m3/` and `reports/lr3/security/` for original logs, metadata, explicit source SHAs, summaries and a SHA-256 manifest. The commands below collect evidence in a new directory outside the main working tree. Copy the vetted bytes into the assigned report directory in a separate evidence worktree. Record collected, passed, failed, skipped, errors, warnings, pytest duration, wall duration and exit code. Keep commands, node IDs, failure excerpts, baseline provenance, diff and source verification. Avoid committing synthetic databases, environments, credentials, session material or temporary files. Review traces for secrets before publication and retain raw bytes for publishable evidence.

## M1 — Варченко Микола · stale moderation

FR-19, AC-07.12, TR-0055/TR-0269, API-21. Scope: `app/services/internships.py::InternshipService.moderate()`.

```diff
-            if current.status != "Pending Review" or revision != current.review_revision:
+            if current.status != "Pending Review" or (
+                action != "reject" and revision != current.review_revision
+            ):
                 raise StaleReview
```

Keep RBAC, `revision > cycles`, the Pending Review guard, Approve and transactional history unchanged. On a synthetic DB create a complete Draft, send it, reject revision 1, change places, send again and verify Pending Review revision 2. Capture the full internship row and ordered history. Use API-21 to reject with known revision 1 and a valid comment. On R0/fixed expect HTTP 409 STALE_REVIEW and identical row, revision, timestamps, rejection snapshot, comment and history. On M1 expect HTTP 200, Rejected at revision 2, the new rejection comment and exactly one Pending Review → Rejected event. On fresh equivalent fixtures check unknown revision 404 and stale Approve 409 to bound the change.

T0/T1 kill oracle: `tests/api/test_moderation.py::test_send_queue_rejection_and_resubmission`. T1 companion controls in that module: `test_stale_approve_preserves_current_pending_review` and `test_stale_approve_error_does_not_disclose_private_state`. Hypothesis: T0 KILLED, T1 KILLED. For fix manually apply [Skill v1](../.agents/skills/internship-slice/SKILL.md) M05 / SIM-S03, record allowlist limited to the service file, safety review and the independent reviewer's decision on the exact fixed SHA. Restore the original revision guard. Run both repeated target and full T1 sequences below.

## M2 — Запорожець Олександр · rejected Profile PATCH persistence

FR-05, AC-01.2/01.3, TR-0007/TR-0008/TR-0262, API-06 PATCH and API-05 GET. Scope: `app/services/profile.py::ProfileService.patch()`.

```diff
-                if not result.full_name or not result.academic_group:
+                incomplete = not result.full_name or not result.academic_group
+                initial_phone_only = (
+                    changes.keys() == {"phone_number"}
+                    and current.full_name is None
+                    and current.academic_group is None
+                    and current.phone_number is None
+                    and result.phone_number is not None
+                )
+                if incomplete and not initial_phone_only:
                     raise ProfileIncomplete
@@ immediately after the write_transaction block, before the outer except
+            if incomplete:
+                raise ProfileIncomplete
         except Error as error:
```

The synthetic, phone-only initial-profile case reaches the existing update and commit before returning the same error. All other incomplete inputs retain the original early guard. Register a Student and capture API-05 and the full ordered student_profile snapshot. Confirm name, group and phone are null. Advance the aligned clock by one second, PATCH `{"phone_number":"+380501234567"}`, then GET and read SQLite again. Both versions must return 422 PROFILE_INCOMPLETE. R0 must keep GET and the entire row unchanged. M2 must show the new phone on GET and in SQLite, updated_at at the controlled instant, and other fields unchanged.

T0: `tests/api/test_profile.py::test_initial_profile_patch_omission_and_clear`, which checks the error before a later valid PATCH. T1: `tests/api/test_profile.py::test_rejected_phone_only_patch_preserves_initial_profile` (AI-01), checking GET and the full persisted row. `tests/api/test_applications.py::test_rejected_profile_patch_does_not_prevent_application_draft_creation` (HUM-04) covers the related independent Create scenario. Hypothesis: T0 SURVIVED, T1 KILLED. Complete both matrix cells and explain restoration of the atomic boundary. A fixed revision is optional under the approved plan.

## M3 — Максименко Марко · apostrophe round-trip

FR-16/FR-18, AC-07.1/07.10, TR-0044/TR-0053, API-15/16. Scope: `app/data/internships.py::insert_draft()`. Insert these three lines immediately before its `row = connection.execute(` and change only that call's bind tuple.

```diff
+    title, *remaining = _parameters(editable)
+    if isinstance(title, str):
+        title = title.replace("\u0027", "\u2019")
@@ INSERT parameter tuple
-        (company_id, *_parameters(editable), timestamp, timestamp),
+        (company_id, title, *remaining, timestamp, timestamp),
```

Keep the parameterized SQL and shared `_parameters()` unchanged. As Company create Drafts titled `Backend Internship` and `O'Brien Internship`. For each verify POST 201, owner GET 200, consistent ID, Draft status and the title from `SELECT title FROM internship WHERE id = ?`. On R0/fixed compare all three literal values. On M3 only the apostrophe title must differ on all three surfaces. Save `ascii(title)` or `ord(title[1])` to show U+0027 versus U+2019.

T0: `tests/api/test_internships.py::test_draft_creation_and_exact_owner_projection`. T1 kill oracle: `tests/api/test_internships.py::test_draft_title_preserves_ascii_apostrophe_in_response_and_storage` (AI-02). Hypothesis: T0 SURVIVED, T1 KILLED. Restore original title binding for the fix and run both repeated target and full T1 sequences below. Deliver the exact M3/M3-fixed SHAs, scope diffs and qualification results to Гліб.

## Common PowerShell runner

Save the following definitions in `Run-Evidence.ps1` outside the worktrees. Dot-source it after defining your local `$python`, `$repo` and `$out` as shown in either setup. It requires PowerShell 5.1 or later. Each run first verifies the actual app import origin and the worktree versions against the two source SHAs. Keep pytest and Bandit output streams separate.

```powershell
function Assert-Git { if ($LASTEXITCODE -ne 0) { throw "Git exit $LASTEXITCODE" } }

function Invoke-Evidence($label, $cwd, $appSha, $testSha, [string[]]$argv) {
    git -C $cwd diff --exit-code $appSha -- app
    Assert-Git
    git -C $cwd diff --exit-code $testSha -- tests
    Assert-Git
    if (git -C $cwd ls-files --others --exclude-standard -- app tests) {
        throw 'Unexpected untracked app/tests sources'
    }
    Push-Location $cwd
    try {
        $origin = & $python -B -c 'import app; print(app.__file__)'
        if ($LASTEXITCODE -or (Resolve-Path $origin).Path -ne
            (Resolve-Path '.\app\__init__.py').Path) {
            throw 'Imported app from the wrong location'
        }
    } finally { Pop-Location }

    $stdout = Join-Path $out "$label.stdout.log"
    $stderr = Join-Path $out "$label.stderr.log"
    if ((Test-Path $stdout) -or (Test-Path $stderr)) { throw "Evidence exists: $label" }
    $start = [DateTimeOffset]::UtcNow
    $watch = [Diagnostics.Stopwatch]::StartNew()
    $proc = Start-Process -FilePath $python -ArgumentList $argv -WorkingDirectory $cwd -RedirectStandardOutput $stdout -RedirectStandardError $stderr -NoNewWindow -Wait -PassThru
    $watch.Stop()
    [ordered]@{
        label=$label; executable=$python; arguments=$argv; cwd=$cwd; app_import=$origin
        started_utc=$start.ToString('o'); seconds=$watch.Elapsed.TotalSeconds; exit_code=$proc.ExitCode
        app_source=$appSha; app_tree=(git -C $repo rev-parse "${appSha}:app")
        tests_source=$testSha; tests_tree=(git -C $repo rev-parse "${testSha}:tests")
    } | ConvertTo-Json -Depth 4 | Set-Content -Encoding UTF8 (Join-Path $out "$label.metadata.json")
    $proc.ExitCode
}

function Save-Environment {
    $freeze = @(& $python -m pip freeze)
    if ($LASTEXITCODE) { throw 'pip freeze failed' }
    $lock = Join-Path $repo 'requirements-lr3-lock.txt'
    $hash = (Get-FileHash $lock -Algorithm SHA256).Hash
    $locked = @(Get-Content $lock | Where-Object { $_ -match '\S' })
    if ($hash -ne 'c5b31b1f597d3e294294a8c659fcffd523e06709b81a2ee8217b4e199ec0064d' -or
        $locked.Count -ne 39 -or (Compare-Object $locked $freeze)) { throw 'LR3 lock mismatch' }
    $runtime = & $python -c 'import platform,sqlite3,sys; print(sys.executable,sys.version,sqlite3.sqlite_version,platform.platform(),platform.machine()); assert sys.version_info[:2]==(3,14)'
    if ($LASTEXITCODE) { throw 'Unsupported Python or SQLite unavailable' }
    $pip = & $python -m pip --version
    if ($LASTEXITCODE) { throw 'pip version unavailable' }
    $check = & $python -m pip check
    if ($LASTEXITCODE) { throw 'pip check failed' }
    @($runtime; $pip; $check; "Lock SHA-256 $hash"; $freeze) |
        Set-Content -Encoding UTF8 (Join-Path $out 'environment.log')
}

function Save-EvidenceManifest {
    $lines = Get-ChildItem -LiteralPath $out -File | Where-Object Name -ne 'SHA256SUMS' |
        Sort-Object Name | ForEach-Object {
            (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash.ToLowerInvariant() +
                '  ' + $_.Name
        }
    [IO.File]::WriteAllText((Join-Path $out 'SHA256SUMS'),
        ($lines -join [char]10) + [char]10, [Text.UTF8Encoding]::new($false))
}
```

## Микола, Олександр, Марко — setup and run

Run from the existing repository. Enter your own interpreter and the exact human-approved T1 SHA. Stop and reconcile candidate oracles if the frozen tests tree differs. Pick `m1`, `m2` or `m3`.

```powershell
$repo = (git rev-parse --show-toplevel).Trim()
$python = (Resolve-Path -LiteralPath (Read-Host 'Local virtualenv python.exe')).Path
$r0 = '26bb87039ccc0529627d6f0fb502fd52b35c148c'
$t1 = Read-Host 'Approved full T1 freeze SHA'
$id = 'm1'
$runner = (Resolve-Path -LiteralPath (Read-Host 'Full path to Run-Evidence.ps1')).Path
$root = Join-Path (Split-Path $repo -Parent) "sim-lr3-$id"
if (Test-Path -LiteralPath $root) { throw 'Use a new experiment directory' }
$out = Join-Path $root 'evidence'
New-Item -ItemType Directory -Path $out -Force | Out-Null
. $runner
Save-Environment

if ((git -C $repo rev-parse "${r0}:tests") -ne 'c7d728937eb8cb06abe3ffb03a7c692b6775c654' -or
    (git -C $repo rev-parse "${t1}:tests") -ne '468be5ca1035c9b2e80e5bcedcf259b35ffc42fd' -or
    (git -C $repo rev-parse "${t1}:app") -ne '593c7eb31d8de32b0cc14677112a3d8814f166cb' -or
    (git -C $repo rev-parse "${r0}:app") -ne (git -C $repo rev-parse "${t1}:app")) {
    throw 'Baseline mismatch'
}
git -C $repo diff --exit-code $r0 $t1 -- pyproject.toml requirements-lock.txt
Assert-Git

$original = Join-Path $root 'r0'
$mutation = Join-Path $root 'mutation'
$baselineT1 = Join-Path $root 'r0-t1'
$mutantT1 = Join-Path $root 'mutation-t1'
git -C $repo worktree add --detach $original $r0
Assert-Git
git -C $repo worktree add -b "lab03/mutation-$id" $mutation $r0
Assert-Git
git -C $repo worktree add --detach $baselineT1 $t1
Assert-Git
```

Apply only the assigned diff in `$mutation`. Inspect the complete patch before staging. Then:

```powershell
$source = @{
    m1='app/services/internships.py'; m2='app/services/profile.py'; m3='app/data/internships.py'
}[$id]
$changed = @(git -C $mutation status --porcelain --untracked-files=all)
if ($changed.Count -ne 1 -or $changed[0] -ne " M $source") { throw 'Unexpected mutation scope' }
git -C $mutation diff --check
Assert-Git
git -C $mutation add -- $source
Assert-Git
git -C $mutation diff --cached --check
Assert-Git
git -C $mutation commit -m "experiment(lr3): isolate $id"
Assert-Git
$mut = (git -C $mutation rev-parse HEAD).Trim()
if ((git -C $mutation rev-parse 'HEAD^') -ne $r0) { throw 'Mutation parent mismatch' }
git -C $repo worktree add --detach $mutantT1 $t1
Assert-Git
git -C $mutantT1 restore --source=$mut --worktree -- app
Assert-Git
git -C $repo diff $r0 $mut -- app
```

### Qualification outside pytest collection

Save UTF-8 without BOM `control.py` in `$root`. Use the synthetic transactions and HTTP oracles above. The existing `review_app`, `profile_app` and `management` fixtures show the setup to adapt without changing or invoking the fixtures. M1 can reuse HTTP helpers from `tests/api/test_moderation.py`, with a synthetic Moderator provisioned through `SignupService`. Pass `r0` or `mutation` as `sys.argv[1]` to select the expected behavior. Capture only the stated business fields, equality outcomes and HTTP codes. A control ends with exit 0 only when startup and the expected behavior are observed. Archive the exact script.

```python
from datetime import UTC, datetime, timedelta
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path.cwd()))

from fastapi.testclient import TestClient
from app.clock import Clock
from app.config import AppConfig
from app.main import create_app

start = datetime(2026, 12, 4, tzinfo=UTC)
wall = [start]
with TemporaryDirectory(prefix="sim-lr3-control-") as directory:
    db = Path(directory) / "control.sqlite"
    clock = Clock(lambda: wall[0])
    with patch("app.services.auth.monotonic",
               side_effect=lambda: (wall[0] - start).total_seconds()):
        with TestClient(create_app(AppConfig(db), clock=clock)) as client:
            response = client.get("/health")
            assert response.status_code == 200
            print("startup: HTTP 200")
            # Add the assigned behavior control before using this script.
            # Advance wall[0] by timedelta(seconds=1) before each relevant write.
```

```powershell
$ctl = '"' + (Join-Path $root 'control.py') + '"'
if ((Invoke-Evidence 'control-r0' $original $r0 $r0 @($ctl,'r0')) -ne 0) { throw 'R0 control failed' }
if ((Invoke-Evidence 'control-mutation' $mutation $mut $r0 @($ctl,'mutation')) -ne 0) {
    throw 'Mutation qualification failed'
}
```

### Full matrix

Run the first four commands only for missing equivalent local R0 evidence. Compare all collected node IDs with the corresponding R0 listing, not only counts. The reviewed trees contain 328 T0 and 354 T1 cases.

```powershell
Invoke-Evidence 'r0-t0-collect' $original $r0 $r0 @('-m','pytest','--collect-only','-q')
Invoke-Evidence 'r0-t0' $original $r0 $r0 @('-m','pytest','-q')
Invoke-Evidence 'r0-t1-collect' $baselineT1 $r0 $t1 @('-m','pytest','--collect-only','-q')
Invoke-Evidence 'r0-t1' $baselineT1 $r0 $t1 @('-m','pytest','-q')

Invoke-Evidence 'mutation-t0-collect' $mutation $mut $r0 @('-m','pytest','--collect-only','-q')
Invoke-Evidence 'mutation-t0' $mutation $mut $r0 @('-m','pytest','-q')
Invoke-Evidence 'mutation-t1-collect' $mutantT1 $mut $t1 @('-m','pytest','--collect-only','-q')
Invoke-Evidence 'mutation-t1' $mutantT1 $mut $t1 @('-m','pytest','-q')
```

A collection/environment/fixture/startup failure INVALIDATES the cell. KILLED requires a passing R0 oracle and reproducible failure attributable to the qualified change. SURVIVED requires a complete valid exit-0 run. Keep both sets of logs even when the outcome differs from the hypothesis. Compute mutation score per suite only from qualified cells, reporting the actual denominator and incomplete matrix where applicable. When measuring coverage on R0, use `-m pytest -q --cov=app --cov-branch --cov-report=term-missing --cov-report=json:<absolute evidence file>` with distinct output files per suite. Report executable lines and branch destinations with separate denominators.

### Mandatory fail → fix → pass for M1/M3

```powershell
$node = @{
    m1='tests/api/test_moderation.py::test_send_queue_rejection_and_resubmission'
    m3='tests/api/test_internships.py::test_draft_title_preserves_ascii_apostrophe_in_response_and_storage'
}[$id]
Invoke-Evidence 'target-r0' $baselineT1 $r0 $t1 @('-m','pytest','-q',$node)
Invoke-Evidence 'target-fail' $mutantT1 $mut $t1 @('-m','pytest','-q',$node)

$fixWork = Join-Path $root 'fixed'
$fixedT1 = Join-Path $root 'fixed-t1'
git -C $repo worktree add -b "lab03/mutation-$id-fixed" $fixWork $mut
Assert-Git
git -C $fixWork restore --source=$r0 --worktree -- $source
Assert-Git
git -C $fixWork diff -- $source
git -C $fixWork add -- $source
Assert-Git
git -C $fixWork diff --cached --check
Assert-Git
git -C $fixWork commit -m "fix(experiment): restore $id behavior"
Assert-Git
$fixed = (git -C $fixWork rev-parse HEAD).Trim()
git -C $repo worktree add --detach $fixedT1 $t1
Assert-Git
git -C $fixedT1 restore --source=$fixed --worktree -- app
Assert-Git
Invoke-Evidence 'control-fixed' $fixWork $fixed $r0 @($ctl,'r0')
Invoke-Evidence 'target-fixed-1' $fixedT1 $fixed $t1 @('-m','pytest','-q',$node)
Invoke-Evidence 'full-fixed-1' $fixedT1 $fixed $t1 @('-m','pytest','-q')
Invoke-Evidence 'target-fixed-2' $fixedT1 $fixed $t1 @('-m','pytest','-q',$node)
Invoke-Evidence 'full-fixed-2' $fixedT1 $fixed $t1 @('-m','pytest','-q')
Invoke-Evidence 'ruff-fixed' $fixedT1 $fixed $t1 @('-m','ruff','check','app','tests','--select','E4,E7,E9,F,I')
```

Confirm control, both unchanged targeted runs and both full T1 runs pass before requesting independent review. Confirm the fixed production diff restores the intended behavior and the test tree still matches frozen T1. Preserve exact mutation and fix diffs, log summaries and the review decision. M2 proceeds directly to evidence packaging after qualification and its two matrix cells.

## Тимбота Гліб — independent security handoff

The following setup does not require the mutation-run variables. Save and dot-source the common runner above. Use the two exact published or otherwise transferred Git objects from Марко. Confirm the full SHA values and each parent relationship before scanning. All scans use the same local interpreter and installed Bandit, rules and `app/` scope.

```powershell
$repo = (git rev-parse --show-toplevel).Trim()
$python = (Resolve-Path -LiteralPath (Read-Host 'Local virtualenv python.exe')).Path
$runner = (Resolve-Path -LiteralPath (Read-Host 'Full path to Run-Evidence.ps1')).Path
$r0 = '26bb87039ccc0529627d6f0fb502fd52b35c148c'
$t1 = Read-Host 'Approved full T1 freeze SHA'
$m3 = Read-Host 'Full M3 SHA from Marko'
$m3fixed = Read-Host 'Full M3-fixed SHA from Marko'
$root = Join-Path (Split-Path $repo -Parent) 'sim-lr3-security'
if (Test-Path -LiteralPath $root) { throw 'Use a new security directory' }
$out = Join-Path $root 'evidence'
New-Item -ItemType Directory -Path $out -Force | Out-Null
. $runner
Save-Environment

if ((git -C $repo rev-parse "${m3}^") -ne $r0 -or
    (git -C $repo rev-parse "${m3fixed}^") -ne $m3) { throw 'M3 ancestry mismatch' }
foreach ($range in @(@{base=$r0;tip=$m3}, @{base=$m3;tip=$m3fixed})) {
    $files = @(git -C $repo diff --name-only $range.base $range.tip)
    Assert-Git
    if ($files.Count -ne 1 -or $files[0] -ne 'app/data/internships.py') { throw 'M3 scope mismatch' }
    git -C $repo diff $range.base $range.tip -- app/data/internships.py
}
foreach ($case in @(
    @{label='r0';sha=$r0}, @{label='m3';sha=$m3}, @{label='m3-fixed';sha=$m3fixed}
)) {
    $dir = Join-Path $root $case.label
    git -C $repo worktree add --detach $dir $case.sha
    Assert-Git
    $json = '"' + (Join-Path $out ("bandit-" + $case.label + '.json')) + '"'
    Invoke-Evidence ("bandit-" + $case.label) $dir $case.sha $case.sha @('-m','bandit','-r','app','-f','json','-o',$json)
}

$final = Join-Path $root 'frozen-t1'
git -C $repo worktree add --detach $final $t1
Assert-Git
Invoke-Evidence 'ruff-frozen-t1' $final $r0 $t1 @('-m','ruff','check','app','tests','--select','E4,E7,E9,F,I')
git -C $final restore --source=$m3fixed --worktree -- app
Assert-Git
Invoke-Evidence 'ruff-m3-fixed-t1' $final $m3fixed $t1 @('-m','ruff','check','app','tests','--select','E4,E7,E9,F,I')
```

First check JSON scan errors, then compare rule ID, relative location, severity, confidence and finding content. A valid JSON report with findings, no scan errors and exit 1 is a scan result. A zero delta for M3 is acceptable. Keep BND-01 (B608 applications.py:54), BND-02 (B608 applications.py:65) and BND-03 (B101 auth.py:151) as NOT VERIFIED regarding actual defects until independently established. The findings registry records ID, source, code SHA, claim, status, verification method, evidence and decision. Absence of findings gives no general assurance. Complete with three JSON reports, raw logs, paired source SHA metadata, finding decisions and final Ruff PASS. [Historical Bandit baseline](lr3-baseline-results.md#bandit)

## Package and publish evidence

Copy the exact control script with `Copy-Item -LiteralPath (Join-Path $root 'control.py') -Destination $out` for M1/M2/M3. Run `Save-EvidenceManifest` after writing final summaries, diffs, the control script and review evidence. Record baseline reuse by reference and SHA-256 when applicable. Use a separate evidence branch/worktree from the approved documentation branch, with the destination chosen below. Copy by file, preserve bytes, verify hashes of the copied files and verify staged blobs against the same manifest before any evidence publication. Keep the four destinations separate.

```powershell
# For Микола, Олександр and Марко respectively use m1, m2 or m3.
# For Гліб set $relative = 'reports/lr3/security'.
$relative = "reports/lr3/mutations/$id"
Save-EvidenceManifest
$evidenceTree = (Resolve-Path -LiteralPath (Read-Host 'Separate evidence worktree path')).Path
$destination = Join-Path $evidenceTree $relative
if (Test-Path -LiteralPath $destination) { throw 'Evidence destination already exists' }
New-Item -ItemType Directory -Path $destination | Out-Null
Get-ChildItem -LiteralPath $out -File | ForEach-Object {
    Copy-Item -LiteralPath $_.FullName -Destination $destination
}
foreach ($line in Get-Content (Join-Path $destination 'SHA256SUMS')) {
    $hash,$name = $line -split '  ',2
    if ((Get-FileHash -LiteralPath (Join-Path $destination $name)).Hash -ne $hash) {
        throw "Copied evidence differs: $name"
    }
}
```
