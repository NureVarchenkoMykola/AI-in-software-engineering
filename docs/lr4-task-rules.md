# Олександр · LR4 · lab04/rules

Виконай один обмежений етап у Student Internship Manager. Спільний baseline INT-06 — тег lab04-team-baseline. Починай після публікації й звір повний SHA з протоколом Давида. Працюй у чистому checkout без перезапису чужих змін. Запускай у PowerShell з кореня. Якщо гілку вже створено, перевір її стан замість повторного створення.

```powershell
git status -sb
git fetch --no-tags origin
if ($LASTEXITCODE) { throw 'Fetch failed' }
git fetch origin refs/tags/lab04-team-baseline:refs/tags/lab04-team-baseline
if ($LASTEXITCODE) { throw 'Tag unavailable' }
$base = git rev-parse 'refs/tags/lab04-team-baseline^{commit}'
if ($LASTEXITCODE -or $base -ne (Read-Host 'SHA командного baseline від Давида')) { throw 'Baseline mismatch' }
git merge-base --is-ancestor $base origin/lab04/integration
if ($LASTEXITCODE) { throw 'Baseline unavailable' }
git switch -c lab04/rules $base
if ($LASTEXITCODE) { throw 'Check existing branch before continuing' }
git rev-parse HEAD
```

Прочитай docs/requirements.md §17, docs/api-contract.md API-27, docs/architecture.md §16 та Skill internship-slice v2. На §2, D01–D04 і власних синтетичних текстах перевір пріоритет доступу над API, заперечення втрати даних, конфлікти впливу та ключі карток. Додай власний регресійний випадок, обґрунтуй виправлення за потреби. Дубль ключа вже перевірено в INT-04, не дублюй його.

Перевір Unicode, заперечення, пріоритети, всі чотири картки, scoring, tie-break, Top-2, C-OTHER, детермінізм і обмеження summary. Додай власні загальні regression cases й незалежний DEV-розрахунок. Без оптимізації за TRI.

Змінюй тільки `docs/lr4-review-rules.md`, `app/ai/rules.py`, `app/ai/cards.py`, `data/category_cards.json`, `tests/unit/test_triage_rules.py`. Не змінюй старі assertions, еталони чи залежності. Не запускай TEST, A1–A4 або парне оцінювання до freeze. Перевір однакові результати для всіх порядків карток, Top-2 за кількістю різних ключів і нуль → C-OTHER. Додай таблицю score для DEV та розбір одного конфлікту.

```powershell
$python = '.\.venv-lr3\Scripts\python.exe'
& $python -m pytest -q tests/unit/test_triage_rules.py
& $python -c "from scripts.lr4_dev import evaluate; print(evaluate())"
& $python -m ruff check app tests scripts --select E4,E7,E9,F,I
git diff --check
git status -sb
```

Створи власний незалежний review report у docs/lr4-review-rules.md для свого коміту та PR. У звіті вкажи baseline, свій SHA, дозволені й змінені файли, гіпотезу, фактичні результати, команди, час, warnings, exit codes, очищений stdout і межі висновків. Відокрем пропозиції Codex від особистого рішення. Не вигадуй приймання.

Після перевірки diff та дозволу автора додай лише перевірені зміни через git add -- з конкретними шляхами, виконай git diff --cached --check і створи змістовний локальний коміт. За відсутності змін передай звіт без порожнього коміту. Після явного дозволу на публікацію виконай `git push -u origin lab04/rules`. Відкрий PR із lab04/rules у lab04/integration, додай докази й запроси рецензента. Незалежний рецензент — Гліб. Звір конфлікти з integration перед злиттям, не перезаписуй роботу над агентом. Не зливай PR самостійно.
