# LR4-INT-04 · контроль виконання agent-v1

Батьківський SHA 2bacf4d77c9733f36fe501751043e82615220ba4, lab04/integration, Windows, Python 3.14.5, .venv-lr3. Перевірити дерева через git rev-parse HEAD:app HEAD:scripts HEAD:tests у коміті INT-04.

| Об’єкт | Git SHA |
|---|---|
| app | b1a0444c8b6b5770a394cdcdaa5e3b6716908bd2 |
| scripts | 9b0d5b8f638a8d2a5f4e1181242ace873d444064 |
| tests першого повного запуску | f993ba7c38a4f1e77ff231952f911c14c476168e |
| tests після виправлення годинників | 2964cd6edff25b196923ef70628a1565c8f6664d |
| app/ai/prompts.py (base-v1 та agent-v1) | 2d1f1bc8bad37f10605f8d70729196c0dbd94051 |
| app/ai/rules.py | 8d89877c26ab0c88754b7daf4efa5b4a18042518 |
| data/category_cards.json | 895fd6fe3e368aa288263a502cb0efdbcc6d2e5a |

Дані звірено за SHA-256 INT-01. Правила й картки незмінні. Це ідентифікація перевіреного коду. Остаточний freeze PENDING.

## Відтворення

```powershell
.\.venv-lr3\Scripts\python.exe -m pytest -q tests/unit/test_triage_rules.py tests/unit/test_triage_provider.py tests/unit/test_triage_agent.py tests/api/test_triage.py tests/api/test_triage_semantics.py tests/api/test_triage_agent_paths.py --cov=app.ai --cov=app.api.triage --cov=app.services.triage --cov-branch --cov-report=term-missing --cov-report=json:reports/lr4/int04-coverage.json
.\.venv-lr3\Scripts\python.exe -m pytest -q
.\.venv-lr3\Scripts\python.exe -m ruff check app tests scripts --select E4,E7,E9,F,I
.\.venv-lr3\Scripts\python.exe -m ruff format --check app/ai/adapter.py app/ai/agent.py app/ai/base.py app/ai/prompts.py app/ai/schemas.py app/api/triage.py app/config.py app/main.py app/services/triage.py tests/unit/test_triage_agent.py tests/unit/test_triage_rules.py tests/unit/test_triage_provider.py tests/api/test_triage.py tests/api/test_triage_agent_paths.py scripts/lr4_pairs.py
git diff --check
git diff --cached --check
```

COVERAGE_FILE — унікальний тимчасовий файл за межами Git. Консольний stdout/stderr записано через Tee-Object в UTF-8 з LF, корінь checkout й тимчасові шляхи замінено на <repo> та <tmp>. У першому traceback частина кирилиці синтетичного аргументу не збереглася через кодування консолі. У коді використано 2049 двобайтових символів.

### Діагностика

Початковий збір нових тестів перервано через однакові імена test_triage_agent.py. API-файл перейменовано на test_triage_agent_paths.py. Ruff I001 виправлено видаленням зайвого рядка між імпортами. Повторний запуск unit-агента та двох OpenAPI-перевірок дав 50 passed за 1,29 с. [Ruff](int04-ruff.txt) і [format](int04-format.txt) для 15 змінених Python-файлів пройшли з exit 0.

[Перший повний запуск](int04-full-initial.txt) — 549 passed, 1 failed, 0 skipped, 1 warning, 228,00 с, exit 1. У test_agent_api[size-2] підготовка практики дала 500 замість 201 на API-15 до запуску агента. У цьому traceback код помилки відповіді не зафіксовано. [Контрольний дослід](int04-clock.txt) відтворив 500 CLOCK_UNSAFE на API-15 з фіксованим wall clock та зсувом монотонного часу авторизації на 1,1 с. За нульового зсуву отримано 201. Це узгоджується з порогом _checked_now. Фікстура тепер синхронно фіксує обидва джерела часу як у application_app. Жодних змін до захисту авторизації, perf_counter або очікуваних результатів. Повтор повного набору потрібен для перевірки виправлення.

## Докази обмежень і попереднього контракту

[Аудит та синтетичний журнал](int04-audit.txt) — шість окремих запусків сервісу на порожньому тексті. Час вимірював perf_counter без HTTP. Це діагностика коду, а не парний контрольний експеримент. Для schema validity потрібно підсумовувати raw_valid окремих attempts.

| Сценарій | Прийняті дії | Передані ID | Спроби | Валідність спроб |
|---|---|---|---:|---|
| disabled | — | — | 0 | N/A |
| finish | finish | — | 1 | true |
| lookup → finish | lookup_card, finish | C-ACCOUNT | 2 | true, true |
| timeout другого виклику | lookup_card | C-ACCOUNT | 2 | true, false |
| повторний lookup | lookup_card | C-ACCOUNT | 2 | true, false |
| unavailable першого виклику | — | — | 1 | false |

M15-AGENT застосовано вручну. test_lookup_finish перевіряє всі чотири ідентифікатори та дослівний текст. test_failure_history перевіряє збої на обох кроках. test_agent_api порівнює усі рядки дев’яти наповнених таблиць і повторний API-16. test_denials та test_provider_after_read параметризовані для обох алгоритмів.

Для A01 зіставлено AST із lab03-verified після вилучення рівно шести доданих INT-03 операторів із копії AST. Усі старі твердження та константи збережено. Видалено з тестової копії OpenAPI тільки path API-27 та Category, Priority, Failure, Suggestion, TriageResponse. Старих посилань на вилучені схеми не лишилося. SHA-256 попереднього документа 23746f523f1704f9896051197458703da453b2ee9b8d2491cd754c16d766eb78 збігається. Негативний контроль test_historical_hash_rejects_old_route_change змінив operationId /health в пам’яті та перевірив падіння саме цього assertion. Це технічна перевірка, незалежне рев’ю Миколи PENDING.

Перевірено 415 унікальних записів CSV з 23 полями та імена функцій для PASS ЛР4. Парний harness перевірено лише на синтетичному тексті. Дані TEST не використовувалися для налаштування, pairs.jsonl не створювався.

## Результати

| Набір | Passed | Failed | Skipped | Warnings | pytest, с | Exit |
|---|---:|---:|---:|---:|---:|---:|
| [ЛР4 до корекції](int04-focused.txt) | 196 | 0 | 0 | 1 | 29,20 | 0 |
| [Перший повний](int04-full-initial.txt) | 549 | 1 | 0 | 1 | 228,00 | 1 |
| [Повний після корекції](int04-full.txt) | 550 | 0 | 0 | 1 | 201,21 | 0 |
| [ЛР4 після корекції](int04-focused-final.txt) | 196 | 0 | 0 | 1 | 24,83 | 0 |

Однакове попередження StarletteDeprecationWarning щодо httpx. У фінальному прогоні coverage змінено тільки ім’я файла JSON на int04-coverage-final.json. [Перший](int04-coverage.json) та [фінальний](int04-coverage-final.json) виміри охоплюють app/ai, app/api/triage.py та app/services/triage.py. Обидва дають 317/317 виконуваних рядків та 64/64 гілок (100%, 3 виключені рядки). test_duplicate_keyword досягає попередньої непокритої гілки CategoryCard. Вимір не поширюється на решту застосунку. У першому traceback для Git прибрано один кінцевий пробіл. Git diff --check виконано після нормалізації.
