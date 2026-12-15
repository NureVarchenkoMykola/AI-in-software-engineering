# Гліб · LR4 · lab04/evaluation

Виконай один обмежений етап у Student Internship Manager. Спільний baseline INT-03 — `2bacf4d77c9733f36fe501751043e82615220ba4`. Починай після публікації цього SHA у lab04/integration. Працюй у чистому checkout без перезапису чужих змін. Запускай у PowerShell з кореня. Якщо гілку вже створено, перевір її стан замість повторного створення.

```powershell
git status -sb
git fetch origin
git merge-base --is-ancestor 2bacf4d77c9733f36fe501751043e82615220ba4 origin/lab04/integration
if ($LASTEXITCODE) { throw 'Baseline unavailable' }
git switch -c lab04/evaluation 2bacf4d77c9733f36fe501751043e82615220ba4
git rev-parse HEAD
```

Прочитай docs/requirements.md §17, docs/api-contract.md API-27, docs/architecture.md §16 та Skill internship-slice v2. Незалежно перерахуй DEV і пошук. Підготуй каркас оцінювача та тести виключно на синтетичних даних. Заплануй розділення id/expected_* від двох полів вводу. Використай синтетичний список attempts з raw_valid та latency_ms, зокрема timeout і unavailable. Не створюй фінальних результатів.

Змінюй тільки `scripts/evaluate_triage.py`, `tests/unit/test_triage_metrics.py`. Не змінюй старі assertions, еталони чи залежності. Не запускай TEST, A1–A4 або парне оцінювання до freeze. Звір 4/4 за трьома DEV-метриками. На синтетичній вибірці перевір знаменники accuracy, Hit@2, fallback, schema validity за всіма спробами, N/A за нуля, медіану і максимум. Додай ручний розрахунок і порівняння з тестами.

```powershell
$python = '.\.venv-lr3\Scripts\python.exe'
& $python -m pytest -q tests/unit/test_triage_metrics.py tests/unit/test_triage_rules.py
& $python -c "from scripts.lr4_dev import evaluate; print(evaluate())"
& $python -m ruff check app tests scripts --select E4,E7,E9,F,I
git diff --check
git status -sb
```

У звіті вкажи baseline, свій SHA, дозволені й змінені файли, гіпотезу, фактичні результати, команди, час, warnings, exit codes, очищений stdout і межі висновків. Відокрем пропозиції Codex від особистого рішення. Не вигадуй приймання.

Після перевірки diff та дозволу автора додай лише перевірені зміни через git add -- з конкретними шляхами, виконай git diff --cached --check і створи змістовний локальний коміт. За відсутності змін передай звіт без порожнього коміту. Після явного дозволу на публікацію виконай `git push -u origin lab04/evaluation`. Відкрий PR із lab04/evaluation у lab04/integration, додай докази й запроси рецензента. Незалежний рецензент — Микола. Звір конфлікти з INT-04 перед злиттям, не перезаписуй роботу над агентом. Не зливай PR самостійно.
