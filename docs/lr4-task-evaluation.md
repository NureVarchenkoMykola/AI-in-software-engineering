# Гліб · LR4 · lab04/evaluation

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
git switch -c lab04/evaluation $base
if ($LASTEXITCODE) { throw 'Check existing branch before continuing' }
git rev-parse HEAD
```

Прочитай docs/requirements.md §17, docs/api-contract.md API-27, docs/architecture.md §16 та Skill internship-slice v2. Незалежно перерахуй DEV і пошук. Відтвори готовий оцінювач у новому каталозі, незалежно обчисли macro-F1 і матрицю вручну, додай власні синтетичні тести. Перевір розділення id/expected_* від двох полів вводу. Використай синтетичний список attempts з raw_valid та latency_ms, зокрема timeout і unavailable. Не створюй фінальних результатів.

Перевір category, priority, joint accuracy, Hit@2, schema validity, fallback rate, latency, macro-F1, confusion matrix, ізоляцію expected, freeze guard і заборону перезапису. Повтори CLI з новим run-id, порівняй стабільні поля. Додай окремий файл власних тестів.

Змінюй тільки `docs/lr4-review-evaluation.md`, `tests/unit/test_lr4_independent_metrics.py`, `docs/lr4-independent-metrics.md`. Не змінюй старі assertions, еталони чи залежності. Не запускай TEST, A1–A4 або парне оцінювання до freeze. Звір 4/4 за трьома DEV-метриками. На синтетичній вибірці перевір знаменники accuracy, Hit@2, fallback, schema validity за всіма спробами, N/A за нуля, медіану і максимум. Додай ручний розрахунок і порівняння з тестами.

```powershell
$python = '.\.venv-lr3\Scripts\python.exe'
& $python -m pytest -q tests/unit/test_triage_metrics.py tests/unit/test_triage_rules.py tests/unit/test_lr4_independent_metrics.py
& $python -m scripts.evaluate_triage --dataset dev --run-id hlib-dev
& $python -c "from scripts.lr4_dev import evaluate; print(evaluate())"
& $python -m ruff check app tests scripts --select E4,E7,E9,F,I
git diff --check
git status -sb
```

Створи власний незалежний review report у docs/lr4-review-evaluation.md для свого коміту та PR. У звіті вкажи baseline, свій SHA, дозволені й змінені файли, гіпотезу, фактичні результати, команди, час, warnings, exit codes, очищений stdout і межі висновків. Відокрем пропозиції Codex від особистого рішення. Не вигадуй приймання.

Після перевірки diff та дозволу автора додай лише перевірені зміни через git add -- з конкретними шляхами, виконай git diff --cached --check і створи змістовний локальний коміт. За відсутності змін передай звіт без порожнього коміту. Після явного дозволу на публікацію виконай `git push -u origin lab04/evaluation`. Відкрий PR із lab04/evaluation у lab04/integration, додай докази й запроси рецензента. Незалежний рецензент — Микола. Звір конфлікти з integration перед злиттям, не перезаписуй роботу над агентом. Не зливай PR самостійно.
