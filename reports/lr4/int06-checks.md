# INT-06 · локальні перевірки

SHA a47102f72e6e19944cbb0a3211a3a76db6f0fb6f, Python 3.14.5, .venv-lr3. Наступні зміни лише документи та докази. Незалежний review PENDING.

| Команда через python -m | Доказ | Результат |
|---|---|---|
| pytest --collect-only -q | [collection](int06-collect.txt) | 570, 0,79 с, exit 0 |
| pytest -q | [повна регресія](int06-full.txt) | 570 passed, 0 failed, 0 skipped, 1 StarletteDeprecationWarning щодо httpx, 190,81 с, exit 0 |
| ruff check app scripts tests --select E4,E7,E9,F,I | stdout All checks passed | PASS |
| ruff format --check scripts/lr4_freeze.py | 1 file already formatted | PASS |
| bandit -f json за переліком modules | [app](int06-bandit-production.json) | 11 файлів, 630 LOC, 0 findings, exit 0 |
| bandit -f json за переліком modules | [scripts/tests](int06-bandit-support.json) | 16 файлів, 1838 LOC, 0 HIGH, 1 MEDIUM, 231 LOW, exit 1 |

Повний запуск один. Звірено список T1 з reports/lr3/security/final/r0-t1-nodes.json з урахуванням кратності. Дві параметризації test_logout_rejects_missing_invalid_and_unknown_bearer відрізняються лише очищенням заголовків. Після однакового маскування 354 з 354, додаткових 216. У test_auth.py змін немає. Логи є redacted evidence. Bandit має ті самі кількості за severity, що INT-05, без suppression. [Реєстр](../../docs/lr4-findings-registry.md).

## Coverage.py 7.18.0

Окремий coverage run --branch -m pytest -q на tests/api/test_triage*.py, tests/unit/test_triage*.py і tests/unit/test_lr4_evaluation.py дав 216 passed, 1 warning, 28,58 с, exit 0. Два coverage json --include з окремими списками, без тестів у знаменниках.

| Набір | Рядки | Гілки | Виключення |
|---|---|---|---|
| [9 модулів тріажу](int06-triage-coverage.json) | 317/317 | 64/64 | app/ai/adapter.py 8–10, Protocol |
| [5 модулів оцінювача](int06-evaluation-coverage.json) | 209/231 | 49/66 | 0 |

Початкова перевірка числа файлів після створення JSON завершилася AssertionError. До фільтра було також додано старий lr4_dev.py, який не імпортувався. Повторна перевірка складу обох JSON пройшла для 9 та 5 файлів. Покриття lr4_dev.py і всього застосунку не заявляємо. CLI контрольних запусків не виконувався.

## Skill v2 і freeze

AGENTS.md не знайдено. Ручна звірка internship-slice v2, M01–M14 у references/slices.md збережені. M15-RULE, HTTP, PROVIDER, AGENT, SEM відповідають модулям правил, HTTP, адаптера, агента і test_triage_semantics.py. Перевірено allowlist, AC .1–.10, traceability, історичну проєкцію OpenAPI, read-only snapshots, ліміти та fallback. Додаткові інтеграційні тести й scripts належать окремим завданням INT. Мережеві та Git-дії виконані за прямим завданням Давида. Штатного тесту автоматичного вибору немає, selection NOT VERIFIED. [Guard](int06-guard.txt) і [умови](../../docs/lr4-freeze-checklist.md).
