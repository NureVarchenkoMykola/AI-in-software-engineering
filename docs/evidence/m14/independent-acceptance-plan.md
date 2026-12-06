# Незалежне фінальне приймання G10

Статус — **NOT RUN**. Програмний baseline M14 — `5800942839c6bfb9f9a8ea148dbc61d64d4bed23`. Виконавець фіксує своє ім’я, дату, середовище й фактичний результат. Для перевірки фінального комплекту додатково вкажіть SHA погодженого документаційного коміту та звірте, що він не змінює програмні файли, тести або lock від M14.

## Чистий запуск

Команди PowerShell із кореня основного клону. Перед початком перевірте, що сусіднього каталогу `sim-g10-review` ще немає.

```powershell
git status --short --branch
git worktree add --detach ..\sim-g10-review 5800942839c6bfb9f9a8ea148dbc61d64d4bed23
Set-Location ..\sim-g10-review
git rev-parse HEAD
git status --short --branch
py -3.14 -m venv .venv
$python = (Resolve-Path .\.venv\Scripts\python.exe).Path
& $python --version
& $python -c "import sqlite3; print(sqlite3.sqlite_version)"
& $python -m pip install -r requirements-lock.txt
& $python -m pip check
& $python -m pytest -q --durations=10
& $python -m ruff check app tests --select E4,E7,E9,F,I
git diff --check
git status --short --branch
```

Фіксуйте `$LASTEXITCODE` одразу після кожної перевірки. Для smoke run використайте команди з [фінального README](../../../README.md) і новий тимчасовий SQLite-файл. На точному програмному SHA перевірте запуск і health, використовуючи інструкції з погодженого документаційного коміту. Окремо виконайте або засвідчіть [ручне демо](manual-demo-plan.md). У доказах використовуйте синтетичні дані та вилучайте токени, паролі й локальні приватні шляхи.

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

Рев’юер обирає **ACCEPTED**, **CHANGES REQUESTED** або **REJECTED** після перегляду доказів. Тег `lab02-implemented` ставить учасник після погодженого приймання SHA, чистого прогона, демонстрації та завершення документації й трасування.
