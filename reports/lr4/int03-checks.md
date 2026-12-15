# LR4-INT-03 · перевірка base-v1

Локальний Windows, Python 3.14.5, .venv-lr3. Батьківський коміт 06988a51973e7ac1f1ec86b124d78fde5f8b4e53. Перевірені Git trees app b81fac81506c4c58228e4946e6ab3759e55e07bd і tests ce2b2d7523ca6197108ca93888dc73c9f64699d6. Перевірити через git rev-parse HEAD:app HEAD:tests на коміті INT-03.

| Git blob | SHA |
|---|---|
| app/ai/rules.py | 8d89877c26ab0c88754b7daf4efa5b4a18042518 |
| data/category_cards.json | 895fd6fe3e368aa288263a502cb0efdbcc6d2e5a |
| app/ai/prompts.py (base-v1) | aa5ae430097c5d30e2307bab7f5beefc3a74db0f |

Правила, дані й картки незмінні. До TEST потрібен окремий freeze після агентної інтеграції та review. Під час зміни prompt оновити BASE_VERSION, зберегти Git SHA реалізації, карток, обох prompt і провайдера та перевірити відсутність незакомічених змін перед контролем.

## Команди з кореня

```powershell
.\.venv-lr3\Scripts\python.exe -m pytest -q tests/unit/test_triage_rules.py tests/unit/test_triage_provider.py tests/api/test_triage.py tests/api/test_triage_semantics.py --cov=app.ai --cov=app.api.triage --cov=app.services.triage --cov-branch --cov-report=term-missing --cov-report=json:reports/lr4/int03-coverage.json
.\.venv-lr3\Scripts\python.exe -m pytest -q
.\.venv-lr3\Scripts\python.exe -m ruff check app tests --select E4,E7,E9,F,I
.\.venv-lr3\Scripts\python.exe -m ruff format --check app/ai/adapter.py app/ai/base.py app/ai/prompts.py app/api/triage.py app/services/triage.py tests/unit/test_triage_provider.py tests/api/test_triage.py tests/api/test_triage_semantics.py app/main.py app/config.py tests/api/test_a01_review_regressions.py
git diff --check
git diff --cached --check
```

COVERAGE_FILE під час вимірювання вказував на унікальний тимчасовий файл поза репозиторієм. Текстовий stdout/stderr записано через PowerShell Tee-Object в UTF-8. Локальні шляхи є у warning, перевірити перед публікацією.

| Доказ | Passed | Failed | Skipped | Warnings | pytest, с | Exit |
|---|---:|---:|---:|---:|---:|---:|
| [Усі ЛР4](int03-focused.txt) | 122 | 0 | 0 | 1 | 8.03 | 0 |
| [Повний набір](int03-full.txt) | 476 | 0 | 0 | 1 | 165.75 | 0 |

Один повний запуск. 354 випадки T1 та 122 ЛР4 (80 INT-02, 30 provider, 12 API включно з M15-SEM). Обидва прогони показали StarletteDeprecationWarning щодо httpx. [Ruff](int03-ruff.txt) та [format](int03-format.txt) exit 0. Перше format --check виявило потребу форматування main.py і test_a01_review_regressions.py, після форматування всі 11 змінених файлів PASS.

[Coverage JSON](int03-coverage.json) стосується лише app/ai, app/api/triage.py та app/services/triage.py на сфокусованому прогоні. Рядки 234/235 = 99,57%, гілки 47/48 = 97,92%. Не виконано відхилення дубльованого ключа app/ai/schemas.py:39. Немає висновку про загальне покриття застосунку.

## Межі T1 й докази

Склад випадків T1 збережено. Через розширення OpenAPI дерево tests не є побайтовою копією Frozen T1. До реалізації у .venv-lr3 знято SHA-256 від json.dumps(app.openapi(), sort_keys=True).encode() на INT-02 без startup. У test_api_modules_import_and_openapi_matches_ai_draft додано перевірку нового path і п’яти компонентів, далі після їх вилучення з документа перевіряється цілий попередній SHA-256 23746f523f1704f9896051197458703da453b2ee9b8d2491cd754c16d766eb78. Всі старі SHA та твердження залишено. Після виключення шести доданих операторів AST збігається з попереднім. Інші старі тести не редагувалися.

- test_base, test_valid_but_wrong і test_denials використовують дев’ять наповнених таблиць включно з прийнятою заявкою, історіями та сповіщенням. Порівнюються всі рядки за rowid через окремі з’єднання плюс GET API-16. Синтетичний коментар додано у fixture. test_provider_after_read перевіряє query_only та завершення транзакції до generate.
- test_byte_boundary перевіряє 4096/4097 UTF-8 з підміною parser на pytest.fail для завеликого вводу. test_invalid_output, test_failures та test_programming_error_propagates розрізняють невалідну відповідь, очікувану відмову й програмну помилку.
- Перевірено CSV (403 унікальних рядки, 23 поля, фактичні імена функцій для PASS ЛР4). M15-AGENT і ручна перевірка summary залишаються NOT RUN. Незалежного рев’ю та автоматичного selection не підтверджено.
