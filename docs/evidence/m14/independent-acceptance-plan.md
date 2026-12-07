# Незалежне фінальне приймання G10

Статус незалежного приймання — **PENDING**, G10 — **OPEN**. Програмний SHA — `4920fa5f4c53352e79d6e153dd8671395969f533`. Микола запускає перевірку після отримання SHA погодженого документаційного коміту. У звіті вказує дату, середовище, обидва SHA та межі незалежності. Попередні рев’ю A01 і патча Гліба залишаються доказами відповідних патчів.

## Чистий запуск

Команди PowerShell із кореня основного клону. Для приймання використайте точний SHA фінального комплекту в окремому чистому worktree.

```powershell
$program = '4920fa5f4c53352e79d6e153dd8671395969f533'
$final = Read-Host 'Повний SHA документаційного коміту'
if ($final -notmatch '^[0-9a-f]{40}$') { throw 'Потрібен повний Git SHA' }
git fetch origin
if ($LASTEXITCODE -ne 0) { throw 'Fetch failed' }
git merge-base --is-ancestor $program $final
if ($LASTEXITCODE -ne 0) { throw 'Unexpected program ancestry' }
git diff --exit-code $program $final -- app tests requirements-lock.txt pyproject.toml .agents
if ($LASTEXITCODE -ne 0) { throw 'Program files differ' }
$review = Join-Path ([IO.Path]::GetTempPath()) ('sim-g10-' + [guid]::NewGuid().ToString('N'))
git worktree add --detach $review $final
if ($LASTEXITCODE -ne 0) { throw 'Checkout failed' }
Set-Location $review
git rev-parse HEAD
git status --short --branch
py -3.14 -m venv .venv
$python = (Resolve-Path .\.venv\Scripts\python.exe).Path
& $python --version
& $python -c "import sqlite3; print(sqlite3.sqlite_version)"
& $python -m pip install -r requirements-lock.txt
& $python -m pip check
$expected = @(Get-Content requirements-lock.txt | Where-Object { $_ -match '^[^#\s]+==' } | Sort-Object)
$installed = @(& $python -m pip freeze | Sort-Object)
$versions = Compare-Object $expected $installed
if ($versions) { $versions; throw 'Installed versions differ from lock' }
& $python -m pytest -q --durations=10
& $python -m ruff check app tests --select E4,E7,E9,F,I
git diff --check $program $final
git diff --check
git status --short --branch
```

Контрольний список Миколи

1. Зафіксувати чистоту checkout до запуску й після нього, точні Python/SQLite/ОС, lock-залежності, pip check, pytest, Ruff, обидва diff check і exit codes. Зберігати `$LASTEXITCODE` одразу після відповідної команди. Очікування для незміненого набору — 328 тестів. У звіт внести фактичний результат, час, warnings і collection errors.
2. За [README](../../../README.md) запустити FastAPI з окремою синтетичною SQLite-БД. Перевірити `/health`, `/docs`, `/openapi.json` і можливість локального bootstrap/provisioning у maintenance. Зафіксувати, які ручні етапи виконані особисто, а які перевірені за артефактами.
3. Перевірити 370 рядків, 23 колонки, унікальність ідентифікаторів, статуси, історію DEF-LR2-01 та [JSON ручного каталогу](catalogue-filter-evidence.json). Звірити SHA-256 із [фінальною верифікацією](final-verification.md). Перевірити докази M07/A01 та межі незалежного Restore Марка.
4. Повернути письмове рішення **ACCEPTED** або **CHANGES REQUESTED** із точним SHA, відхиленнями та посиланнями на докази. У журналах використовувати синтетичні дані й вилучити секрети та локальні приватні шляхи.

## Шаблон звіту

| Поле | Заповнює учасник |
|---|---|
| Рев’юер, дата, незалежність | … |
| Програмний SHA і SHA документації | … |
| Python, SQLite, ОС, pip check | … |
| pytest, час, warnings, collection errors, exit code | … |
| Ruff і git diff --check, exit codes | … |
| Стан Git до та після прогону | … |
| Запуск за README і ручна перевірка, посилання на докази | … |
| Зауваження, обмеження і фактичне рішення | … |

Закриття G10 і створення фінального тегу потребують окремого людського рішення після цього приймання.
