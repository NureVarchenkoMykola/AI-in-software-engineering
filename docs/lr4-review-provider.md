# LR4 — незалежна перевірка Provider та Agent

## 1. Ідентифікація

- Виконавець: Максименко Марко Віталійович.
- Координатор: Тавдгірідзе Давид.
- Незалежний рецензент: Запорожець Олександр.
- Проєкт: Student Internship Manager.
- Гілка: `lab04/provider`.
- Цільова гілка PR: `lab04/integration`.
- Baseline: `lab04-team-baseline`.
- Baseline SHA: `4d2c56dab1fd1a265dbc96892223ddf14d7dc4d0`.
- Git blob перевіреного файла тестів: `0709c4b706d5e9c2483b9ef8a3787ecc11592602`.
- Дата виконання: 15.12.2026.
- Статус: READY FOR REVIEW.

SHA власного коміту буде зафіксовано в PR після
створення коміту. Незалежне приймання ще не отримано.

## 2. Мета та нормативна база

Незалежно перевірити TextProvider, MockLLM, strict validation,
fallback, обмеження UTF-8, M15-SEM та обидва агентні шляхи.

Джерела:

- docs/requirements.md, розділ 17;
- docs/api-contract.md, API-27;
- docs/architecture.md, розділ 16;
- internship-slice Skill v2;
- references/slices.md, M15-PROVIDER, M15-AGENT, M15-SEM;
- docs/lr4-task-provider.md.

Гіпотеза: провайдер і агент дотримуються контракту API-27,
відхиляють невалідні відповіді, не перевищують бюджет
викликів та не змінюють бізнес-дані.

## 3. Середовище

- Windows 11, build 26300.
- Python 3.14.5.
- SQLite 3.50.4.
- pytest 9.2.0.
- Ruff 0.17.6.
- Pydantic 2.14.4 за перевіреним lock-файлом.
- 39 із 39 залежностей відповідають requirements-lr3-lock.txt.
- Розбіжності: 0.
- pip check: No broken requirements found.

Використано наявне ізольоване середовище ЛР3.
Нові залежності не встановлювалися.

## 4. Межі змін

Дозволені файли:

- docs/lr4-review-provider.md
- app/ai/adapter.py
- app/ai/base.py
- app/ai/prompts.py
- tests/unit/test_triage_provider.py

Фактично змінені:

- tests/unit/test_triage_provider.py: 148 доданих рядків;
- docs/lr4-review-provider.md: цей звіт.

Виробничий код, залежності, старі assertions,
еталони та інші тести не змінено.

## 5. Власні додаткові тести

| ID | Сценарій | Кількість | Результат |
|---|---|---:|---|
| MARKO-P01 | 4096 байтів, перший виклик агента | 1 | PASS |
| MARKO-P02 | 4097 байтів, перший виклик | 1 | PASS |
| MARKO-P03 | 4096 байтів після lookup | 1 | PASS |
| MARKO-P04 | 4097 байтів після lookup | 1 | PASS |
| MARKO-P05 | Timeout/unavailable без retry за наявності наступної відповіді | 2 | PASS |
| MARKO-P06 | Незалежність знімка card_ids від мутації списку | 1 | PASS |
| MARKO-P07 | Strict validation вкладеного Suggestion | 12 | PASS |
| Total | | 19 | PASS |

Для MARKO-P01-P04 сформовано коректні JSON-відповіді
з багатобайтовим українським текстом та доповненням
пробілами до точної довжини UTF-8.

MARKO-P05 перевіряє відсутність retry навіть за наявності
наступної валідної відповіді у черзі MockLLM.

MARKO-P07 перевіряє числову категорію, логічний priority,
а також integer, null, list та object замість summary
на обох кроках агента.

## 6. Незалежне відтворення контракту

| Перевірка | Результат |
|---|---|
| TextProvider та ізоляція черг MockLLM | PASS |
| Strict validation | PASS |
| UTF-8 4096/4097 | PASS |
| Timeout | PASS |
| ProviderUnavailable | PASS |
| Invalid JSON та invalid_output | PASS |
| Відсутність retry | PASS |
| M15-SEM | PASS |
| Agent finish | PASS |
| Agent lookup_card -> finish | PASS |
| Невідомий action | PASS |
| Невідомий card_id | PASS |
| Path-like card_id | PASS |
| Повторний lookup | PASS |
| Заборона третього виклику | PASS |
| Трасування прийнятих дій та спроб | PASS |
| Ізоляція стану між запитами | PASS |
| Незмінність БД у HTTP-тестах | PASS |

### 6.1. M15-SEM

Виконано test_valid_but_wrong.

Для косметичного frontend/low дефекту MockLLM повертає
структурно коректне account/high.

Перевірено assertions:

- HTTP 200;
- category=account;
- priority=high;
- source=mock;
- fallback_used=false;
- error_code=null;
- needs_review=true;
- provider_calls=1;
- retrieved_card_ids=[C-FRONTEND].

checked_post підтвердив рівність знімків дев'яти таблиць
SQLite до та після запиту, а також незмінність ресурсу.

Структурна коректність не доводить семантичну правильність.

### 6.2. Base fallback

За результатами успішних HTTP-тестів:

| Сценарій | HTTP | error_code | Calls | БД |
|---|---:|---|---:|---|
| Disabled | 200 | disabled | 0 | unchanged |
| Timeout | 200 | timeout | 1 | unchanged |
| Unavailable | 200 | unavailable | 1 | unchanged |
| Malformed JSON | 200 | invalid_output | 1 | unchanged |

У кожному випадку використано детерміновану пораду правил.

### 6.3. Agent

| Сценарій | HTTP | error_code | Calls | БД |
|---|---:|---|---:|---|
| Finish | 200 | null | 1 | unchanged |
| Lookup + finish | 200 | null | 2 | unchanged |
| Repeat lookup | 200 | invalid_output | 2 | unchanged |
| Unknown action | 200 | invalid_output | 1 | unchanged |
| Unknown card_id | 200 | invalid_output | 1 | unchanged |
| Timeout after lookup | 200 | timeout | 2 | unchanged |
| Unavailable after lookup | 200 | unavailable | 2 | unchanged |

Зазначені значення підтверджені успішними assertions
існуючих HTTP-тестів, а не окремим ручним HTTP-трейсом.

За допомогою unit-тестів додатково підтверджено
raw_valid, card_ids, actions, бюджет викликів та fallback.

## 7. Safety review

- Використано синтетичні fixtures і локальний MockLLM.
- HTTP-тести використовують ізольовану SQLite у tmp_path.
- Реальні зовнішні LLM не викликалися.
- Реальні секрети у звіт не включено.
- Старі assertions не змінено.
- Виробничий код не змінено.
- Перевірено повний diff нового тестового коду.
- Перевірено UTF-8 та синтаксис Python.
- git diff --check завершився з кодом 0.

Проблема відображення кирилиці в PowerShell не була
пошкодженням файла: окрема перевірка UTF-8 пройшла.

## 8. Фактичні результати виконання

### 8.1. Власні тести

UTC: 2026-12-15T15:56:14.6831010+00:00

Команда:

    python -m pytest -q tests/unit/test_triage_provider.py -k marko --tb=short

Очищений stdout:

    19 passed, 30 deselected in 0.28s
    Exit code: 0
    Wall seconds: 0.9707696

### 8.2. Незалежна інтеграційна перевірка

UTC: 2026-12-15T15:57:06.7778810+00:00

Команда:

    python -m pytest -v tests/unit/test_triage_provider.py tests/api/test_triage_semantics.py tests/api/test_triage.py tests/api/test_triage_agent_paths.py tests/unit/test_triage_agent.py -k "not test_pair_harness_synthetic" --tb=no --show-capture=no

| Модуль | Passed |
|---|---:|
| test_triage_provider.py | 49 |
| test_triage_semantics.py | 1 |
| test_triage.py | 14 |
| test_triage_agent_paths.py | 22 |
| test_triage_agent.py | 47 |
| Total | 133 |

Очищений stdout:

    Original tests unchanged: PASS
    UTF-8 encoding: PASS
    Python syntax: PASS
    collected 134 items / 1 deselected / 133 selected
    133 passed, 1 deselected, 1 warning in 15.86s
    Exit code: 0
    Wall seconds: 17.7811477

Warning:

    StarletteDeprecationWarning:
    Using httpx with starlette.testclient is deprecated;
    install httpx2 instead.

Попередження не спричинило падіння тестів.
Залежності залишено без змін.

### 8.3. Ruff

Команда:

    python -m ruff check app tests scripts --select E4,E7,E9,F,I

Фактичний результат:

    All checks passed!
    Ruff exit code: 0

### 8.4. Git та перевірка цілісності

    git diff --check
    Diff exit code: 0

До додавання звіту:

    1 file changed, 148 insertions(+)

Повні локальні журнали:

- marko-targeted.log
- independent-review.log

Журнали збережено поза робочим деревом Git.
У звіті наведено очищені витяги фактичних результатів.

## 9. Використання AI та людські рішення

Замість окремої сесії Codex використано ChatGPT.

AI запропонував план перевірки, додаткові тестові
сценарії, код тестів, команди та проєкт звіту.

Виконавець погодив план MARKO-P01-P07, локально
виконав команди та передав фактичні результати.

Результати не підмінялися прогнозованими значеннями.
Виправлення виробничого коду не знадобилися.
Кількість спроб виправлення після падіння тестів: 0.

Особисте приймання фінального diff, дозвіл на commit
і push фіксуються окремо.

## 10. Обмеження

- Повний регресійний набір проєкту не запускався.
- Контрольний TEST: NOT RUN.
- A1-A4: NOT RUN.
- Парне оцінювання: NOT RUN.
- test_pair_harness_synthetic: DESELECTED до freeze.
- Якість відповідей реальної LLM не оцінювалася.
- Висновок обмежено перевіреними сценаріями та baseline.
- Незалежне приймання Олександром: PENDING.

## 11. Висновок

Незалежно відтворено визначені завданням сценарії
Provider, API-27, M15-SEM та Agent.

Додано 19 тестових випадків.
Усі 133 вибрані тести пройшли.
Ruff та перевірка whitespace пройшли.

Підтверджених дефектів у перевіреній області не виявлено.
Робота готова до незалежного рев'ю.

Статус: READY FOR REVIEW.
