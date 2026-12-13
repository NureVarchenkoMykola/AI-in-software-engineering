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
        $origin = & $python -B -c 'import app.main; print(app.main.__file__)'
        if ($LASTEXITCODE -or (Resolve-Path -LiteralPath $origin -ErrorAction Stop).Path -ne
            (Resolve-Path -LiteralPath '.\app\main.py' -ErrorAction Stop).Path) {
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
    $rawHash = (Get-FileHash -LiteralPath $lock -Algorithm SHA256).Hash
    $hash = & $python -c "from pathlib import Path; import hashlib,sys,subprocess; raw=Path(sys.argv[1]).read_bytes(); normalized=raw.replace(b'\r\n',b'\n'); blob=subprocess.check_output(['git','-C',sys.argv[2],'show',sys.argv[3]+':requirements-lr3-lock.txt']); assert normalized==blob; print(hashlib.sha256(normalized).hexdigest())" $lock $repo $t1
    if ($LASTEXITCODE -ne 0) { throw 'Lock normalization verification failed' }
    $locked = @(Get-Content $lock | Where-Object { $_ -match '\S' })
    if ($hash -ne 'c5b31b1f597d3e294294a8c659fcffd523e06709b81a2ee8217b4e199ec0064d' -or
        $locked.Count -ne 39 -or (Compare-Object $locked $freeze)) { throw 'LR3 lock mismatch' }
    $runtime = & $python -c 'import platform,sqlite3,sys; print(sys.executable,sys.version,sqlite3.sqlite_version,platform.platform(),platform.machine()); assert sys.version_info[:2]==(3,14)'
    if ($LASTEXITCODE) { throw 'Unsupported Python or SQLite unavailable' }
    $pip = & $python -m pip --version
    if ($LASTEXITCODE) { throw 'pip version unavailable' }
    $check = & $python -m pip check
    if ($LASTEXITCODE) { throw 'pip check failed' }
    @($runtime; $pip; $check; "Raw lock SHA-256 $rawHash"; "Normalized lock SHA-256 $hash"; $freeze) |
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


