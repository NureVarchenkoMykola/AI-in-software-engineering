# Микола · LR4 · lab04/api

Виконай один обмежений етап у Student Internship Manager. Спільний baseline INT-05. Починай після публікації й звір повний SHA з протоколом Давида. Працюй у чистому checkout без перезапису чужих змін. Запускай у PowerShell з кореня. Якщо гілку вже створено, перевір її стан замість повторного створення.

```powershell
git status -sb
git fetch origin
$base = git log -1 --format=%H --fixed-strings --grep='feat(lr4): add evaluation harness, reproducible metrics and security verification' origin/lab04/integration
if (!$base -or $base -ne (Read-Host 'INT-05 SHA від Давида')) { throw 'Baseline mismatch' }
git merge-base --is-ancestor $base origin/lab04/integration
if ($LASTEXITCODE) { throw 'Baseline unavailable' }
git switch -c lab04/api $base
git rev-parse HEAD
```

Прочитай docs/requirements.md §17, docs/api-contract.md API-27, docs/architecture.md §16 та Skill internship-slice v2. Зістав API-27 та OpenAPI з вимогами, перевір DTO, роль і власника, а також відсутність змін API-26. Незалежно порівняй test_a01_review_regressions.py з lab03-verified. Додай власну перевірку неврахованого випадку API або виправ доведений дефект.

Змінюй тільки `app/api/triage.py`, `app/services/triage.py`, `tests/api/test_triage.py`, `docs/api-contract.md`. Не змінюй старі assertions, еталони чи залежності. Не запускай TEST, A1–A4 або парне оцінювання до freeze. Тільки власнику 200, відмови 401/403/404/422 без спроб. Дев’ять таблиць незмінні, жоден старий маршрут чи SHA не вилучено. Додай таблицю HTTP і результат звірки OpenAPI.

```powershell
$python = '.\.venv-lr3\Scripts\python.exe'
& $python -m pytest -q tests/api/test_triage.py tests/api/test_a01_review_regressions.py
& $python -m ruff check app tests scripts --select E4,E7,E9,F,I
git diff --check
git status -sb
```

У звіті вкажи baseline, свій SHA, дозволені й змінені файли, гіпотезу, фактичні результати, команди, час, warnings, exit codes, очищений stdout і межі висновків. Відокрем пропозиції Codex від особистого рішення. Не вигадуй приймання.

Після перевірки diff та дозволу автора додай лише перевірені зміни через git add -- з конкретними шляхами, виконай git diff --cached --check і створи змістовний локальний коміт. За відсутності змін передай звіт без порожнього коміту. Після явного дозволу на публікацію виконай `git push -u origin lab04/api`. Відкрий PR із lab04/api у lab04/integration, додай докази й запроси рецензента. Незалежний рецензент — Давид. Звір конфлікти з integration перед злиттям, не перезаписуй роботу над агентом. Не зливай PR самостійно.
