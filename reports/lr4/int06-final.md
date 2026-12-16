# INT-06 · інтеграційні перевірки 16.12.2026

[Командне приймання](../../docs/lr4-integration-audit.md). Fast-forward з 557fa62 до b1a6c0d743d279573babdfc81ca35ecc3520fa7f. Єдина локальна зміна виконуваних файлів перед запуском — Ruff format для tests/unit/test_triage_provider.py з перевіркою AST. Фінальний SHA визначається через git rev-parse 'lab04-pre-evaluation^{commit}'. Маніфест формується окремо від коміту.

## Відтворення

З кореня через .venv-lr3, Python 3.14.5. Версії 39/39 прямих записів requirements-lr3-lock.txt звірено через importlib.metadata. pip check exit 0. [Команди, перевірки та зведення Bandit](int06-final-checks.json).

| Перевірка | Результат |
|---|---|
| [pytest --collect-only -q](int06-final-collect.txt) | 615, 1,51 с, exit 0 |
| [coverage run --branch з повним pytest](int06-final-full.txt) | 615 passed, 0 failed, 0 skipped, 0 deselected, 1 warning, 201,73 с, exit 0 |
| [Тріаж, 9 модулів](int06-final-triage.json) | 324/324 рядків, 66/66 гілок. Виключені три рядки Protocol в adapter.py |
| [Оцінювач, 5 модулів](int06-final-evaluation.json) | 210/231 рядків, 50/66 гілок, виключено 0 |
| Ruff check app tests scripts --select E4,E7,E9,F,I | exit 0 |
| Ruff format --check для шести Python-файлів командного diff | exit 0 після виправлення одного файлу |
| Bandit production / scripts і tests | exit 0 / 1, 0 / 315 спрацювань, див. [розбір](../../docs/lr4-security-review.md) |

Один повний запуск, StarletteDeprecationWarning щодо httpx. Команди в першому рядку логів, локальні шляхи та параметризовані Bearer замасковано. Враховано всі 354 T1 за списком r0-t1-nodes.json з однаковою нормалізацією та кратністю, додано 261 випадок ЛР4. Проєкція OpenAPI від командного тегу без змін. Історичні SHA перевірено тестом test_api_modules_import_and_openapi_matches_ai_draft, негативний контроль test_historical_hash_rejects_old_route_change пройшов. Покриття обмежене зазначеними модулями.

[DEV 1](int06-final-dev1/results.json) і [DEV 2](int06-final-dev2/results.json) у base/disabled збігаються за записами та метриками після виключення часу й run_id. Category, priority, joint і Hit@2 по 4/4. Macro-F1 1. Контрольні експерименти не запускалися.

[Хеші оригіналів](int06-history-audit.txt) перевірено. У b1a6c0d перевірено 288 нових Git-об’єктів, з них 161 blob. Відокремлено незмінні рядки документів ЛР3 та публічний PGP-підпис коміту 557fa62. Перед передачею повторити перевірку на фінальному SHA. Публікувати лише гілку та анотований тег одним атомарним push без force.
