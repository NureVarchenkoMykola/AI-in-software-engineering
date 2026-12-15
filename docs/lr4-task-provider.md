# Марко · LR4 · lab04/provider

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
git switch -c lab04/provider $base
if ($LASTEXITCODE) { throw 'Check existing branch before continuing' }
git rev-parse HEAD
```

Прочитай docs/requirements.md §17, docs/api-contract.md API-27, docs/architecture.md §16 та Skill internship-slice v2. Перевір порт TextProvider, чергу MockLLM, сценарії timeout та unavailable, 4096/4097 UTF-8 і відсутність retry. Незалежно відтвори M15-SEM. Додай свій тест на межу або виправ підтверджений дефект. Агент уже реалізований. Незалежно повтори обидва шляхи через tests/api/test_triage_agent_paths.py.

Перевір strict validation, невідомі action і card_id, повторний lookup, заборону третього виклику, спільний fallback і trace кожної спроби. Незалежно перевір агентну роботу Давида й додай власні тести слабких місць. Без зовнішніх LLM та реальних секретів.

Змінюй тільки `docs/lr4-review-provider.md`, `app/ai/adapter.py`, `app/ai/base.py`, `app/ai/prompts.py`, `tests/unit/test_triage_provider.py`. Не змінюй старі assertions, еталони чи залежності. Не запускай TEST, A1–A4 або парне оцінювання до freeze. Очікувані збої дають 200 з правилами й одним викликом base. Валідна account/high проходить без fallback. Приклади для review мають містити код збою, фактичні calls і перевірку БД.

```powershell
$python = '.\.venv-lr3\Scripts\python.exe'
& $python -m pytest -q tests/unit/test_triage_provider.py tests/api/test_triage_semantics.py tests/api/test_triage.py tests/api/test_triage_agent_paths.py tests/unit/test_triage_agent.py
& $python -m ruff check app tests scripts --select E4,E7,E9,F,I
git diff --check
git status -sb
```

Створи власний незалежний review report у docs/lr4-review-provider.md для свого коміту та PR. У звіті вкажи baseline, свій SHA, дозволені й змінені файли, гіпотезу, фактичні результати, команди, час, warnings, exit codes, очищений stdout і межі висновків. Відокрем пропозиції Codex від особистого рішення. Не вигадуй приймання.

Після перевірки diff та дозволу автора додай лише перевірені зміни через git add -- з конкретними шляхами, виконай git diff --cached --check і створи змістовний локальний коміт. За відсутності змін передай звіт без порожнього коміту. Після явного дозволу на публікацію виконай `git push -u origin lab04/provider`. Відкрий PR із lab04/provider у lab04/integration, додай докази й запроси рецензента. Незалежний рецензент — Олександр. Звір конфлікти з integration перед злиттям, не перезаписуй роботу над агентом. Не зливай PR самостійно.
