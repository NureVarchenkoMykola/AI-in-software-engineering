# TEAM-03 · LWW-02 для профілю студента

**Student Internship Manager · Лабораторна робота №2 · Запорожець Олександр**

Підзріз M03, сценарій LR2-T06, FR-05 / AC-01.3, API-06. Базова гілка `lab02-preparation`, робоча гілка `lab02/final-oleksandr-concurrency`. Базовий `HEAD` під час перевірок — `8f671ab6ba4d2f9bc63572cbdf3263670db1d2e5`. Перевірено цей checkout з локальним на той час тестом. Git blob SHA перевіреного тестового файла — `fdaf56b359541afaaf491c658a8882130caf6b56`. [Базовий коміт](https://github.com/NureVarchenkoMykola/AI-in-software-engineering/commit/8f671ab6ba4d2f9bc63572cbdf3263670db1d2e5) · [Тест](../../../tests/concurrency/test_same_key_lww.py) · [TEAM-03](../m14/team-contributions.md).

## Вимога й початкове покриття

У `TR-0272` (LWW-02) для заповненого профілю записано дію `PATCH same key in both orders`, очікування `Last successful commit wins`, HTTP `200` і умову `No lost changes to omitted keys; risk same field documented`. D-79 уточнює перечитування поточного стану всередині транзакції, злиття лише явно переданих ключів, валідацію результату й атомарний запис. Architecture §6.4 та API contract §6 описують `BEGIN IMMEDIATE`. Застаріла форма, яка надсилає той самий ключ, може перезаписати його значення. [TR-0272](../../traceability.csv#L273) · [Вимоги §6.4, §6.11 та LR1-D-79](../../requirements.md) · [Архітектура §6.3–6.4](../../architecture.md) · [API-06, §6 і §8](../../api-contract.md).

| Випадок | Доказ на базовому SHA |
|---|---|
| LWW-01 / TR-0271 | `PASS`. `tests/api/test_profile.py::test_concurrent_patches_merge_independent_fields` і `tests/api/test_internships.py::test_concurrent_patches_merge_independent_fields` перевіряють збереження змін у різних ключах. Обидва також пройшли під час поточного цільового запуску. |
| LWW-02 / TR-0272 | `NOT RUN` у матриці. Рядок LR2-T06 у звіті M14 згадує LWW-01/02, але наведений там конкурентний тест змінює `skills` та `interests`. Ці node IDs не підтверджують два порядки commit для одного ключа. |

[Трасування TR-0271/0272](../../traceability.csv#L272) · [Рядок LR2-T06 у M14](../m14/final-verification.md#L38) · [Тест профілю](../../../tests/api/test_profile.py) · [Тест практик](../../../tests/api/test_internships.py).

## Метод і фактичні результати

Два справжні HTTP PATCH через FastAPI `TestClient` змінюють тільки `full_name` того самого авторизованого студента. A надсилає `Student A`, B надсилає `Student B`. `Barrier` пропускає запити після відкриття двох окремих SQLite-з’єднань. На визначеному другим з’єднанні `Event` затримує `BEGIN IMMEDIATE` до повернення з успішного першого `WriteTransaction.commit`. Тест фіксує фактичний порядок після справжніх commit і перевіряє ідентичність об’єктів з’єднань для кожної операції. Таймаути обмежують очікування при збої. [Реалізація тесту](../../../tests/concurrency/test_same_key_lww.py) · [SQLite UoW](../../../app/data/uow.py).

| Фактичний порядок commit | Test node ID | PATCH A / B | Фінальний GET і стан SQLite |
|---|---|---|---|
| A → B | `tests/concurrency/test_same_key_lww.py::test_concurrent_patches_to_same_key_follow_commit_order[a-then-b]` | 200 / 200 | GET 200, `full_name = Student B` в API та БД, PASS |
| B → A | `tests/concurrency/test_same_key_lww.py::test_concurrent_patches_to_same_key_follow_commit_order[b-then-a]` | 200 / 200 | GET 200, `full_name = Student A` в API та БД, PASS |

Для обох сценаріїв `academic_group`, `contact_email`, `phone_number`, `skills`, `interests`, `student_id` і `created_at` зберегли початкові значення. Кожен PATCH повернув власне значення `full_name` та очікувану проєкцію. `updated_at` отримав очікуване значення тестового годинника для успішної зміни. [Твердження тесту](../../../tests/concurrency/test_same_key_lww.py).

## Середовище й перевірки

Linux, CPython `3.14.5`, SQLite `3.53.1`, pytest `9.2.0`, Ruff `0.17.6`. Ізольоване середовище створено поза checkout за `requirements-lock.txt`. Перевірка сумісності всіх 31 пакетів дала exit `0`. У командах нижче `python` означає інтерпретатор із цього середовища. Перед запуском оглянуто diff та імпорти. Тест використовує синтетичні дані, файл БД у `tmp_path` і внутрішній ASGI-транспорт `TestClient`. [Lock-файл](../../../requirements-lock.txt) · [Тест](../../../tests/concurrency/test_same_key_lww.py).

| Команда | Результат | Exit code |
|---|---|---|
| `PYTHONDONTWRITEBYTECODE=1 python -m pytest -p no:cacheprovider -q -rA tests/concurrency/test_same_key_lww.py tests/api/test_profile.py tests/api/test_internships.py` | `59 passed, 1 warning in 16.82s` | `0` |
| `PYTHONDONTWRITEBYTECODE=1 python -m pytest -p no:cacheprovider -q` | `311 passed, 1 warning in 128.58s (0:02:08)` | `0` |
| `python -m ruff check --no-cache app tests --select E4,E7,E9,F,I` | `All checks passed!` | `0` |
| `git diff --check` | Без пробільних діагностик. Повтор з окремим тимчасовим Git-індексом охопив усі три нові файли. | `0` в обох перевірках |

Попередження в обох запусках pytest стосується застарілого використання `httpx` у Starlette `TestClient`. За результатами обох прогонів дефектів продукту не виявлено. Спроб виправлення — `0`.

## Внесок, AI й межі

Олександра призначено виконавцем TEAM-03. У цій сесії він задав базовий SHA, робочу гілку, обидва сценарії приймання і межі змін. Codex проаналізував трасування, підготував тест, виконав локальні перевірки та оформив докази. `internship-slice v1` застосовано вручну за файлом, звіреним із тегом `lab02-skill-v1` (`4fd42d5054321bf78ad4a139c9b3d6457a3c3706`). Автоматична активація Skill і особистий повторний запуск Олександром — `NOT VERIFIED`. [TEAM-03](../m14/team-contributions.md) · [Skill v1](../../../.agents/skills/internship-slice/SKILL.md).

Нові сценарії охоплюють API-06 та один ключ `full_name` у двох контрольованих порядках. Змагальне захоплення writer lock, вичерпання SQLite busy timeout, помилки commit, інші ключі та одноіменний PATCH Internship залишаються поза цим запуском LWW-02. Незалежне приймання інтегрованого SHA — `NOT VERIFIED`. G10 відкритий. [Межі G10](../m14/final-verification.md).
