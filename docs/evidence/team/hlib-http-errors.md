# Тимбота Гліб — DEF-LR2-01: HTTP 405

## Контекст і погодження

- Дата: 2026-12-07. ЛР №2, Student Internship Manager, M14 scoped defect fix.
- База: `lab02-preparation`, commit `8f671ab6ba4d2f9bc63572cbdf3263670db1d2e5`.
- Робоча гілка: `lab02/final-hlib-http-errors`.
- Застосовано вручну `.agents/skills/internship-slice/SKILL.md`, v1; автоматична активація не заявляється.
- Людина погодила підготовку середовища, потім план, AC та точний allowlist: `app/main.py`, `app/api/http.py`, `tests/api/test_http_errors.py`, цей звіт.
- Історичне погодження масштабу викладачем у M14 залишається OPEN; ця робота не є доказом такого погодження або незалежного приймання G10.
- Нормативні документи, наявні тести, залежності та lock не змінено. Після підготовки review-пакета користувач окремо погодив commit і push робочої гілки; фактичний результат перевіряється за Git/GitHub.

## Джерела та нормативний envelope

`docs/api-contract.md` §5.1–5.2: HTTP 405 для відомого маршруту з непідтримуваним методом, збережений `Allow`; обов'язкові `code`, `message`, optional safe `field_errors`. Для цієї помилки:

```json
{"code":"METHOD_NOT_ALLOWED","message":"Метод недоступний"}
```

`docs/traceability.csv`: ERR-METHOD_NOT_ALLOWED (TR-0351, API-07), ERR-P03 (TR-0325, API-17). `docs/evidence/m14/final-verification.md`: DEF-LR2-01. Architecture §3: HTTP mapping належить API-шару. Requirements §6.1.12 та API contract §3/API-22/API-23: CandidateRepresentation має рівно сім дозволених полів.

## Before / after та причина

На незміненому production-коді базового commit виконано локальну TestClient-пробу `PUT /health` з lifespan та тимчасовою SQLite, exit 0: status **405**, `Allow: GET`, body `{"detail":"Method Not Allowed"}`. Жодної робочої БД не використано.

До production-патча додано регресійні тести. Команда `.venv/bin/python -m pytest -q tests/api/test_http_errors.py`: **5 failed, 8 passed, 1 warning in 0.85s**, exit **1**. Усі п'ять failures — неправильний envelope 405; статус та Allow уже відповідали очікуванням. Нові 405-тести не запускають lifespan і перевіряють, що БД не створено.

Причина: router-generated `starlette.exceptions.HTTPException(405)` оброблявся стандартним FastAPI handler до виконання доменного route handler. У `app/api/http.py` додано вузький handler: лише 405 перетворюється через наявний `error_response`; вихідні exception headers, включно з Allow, переносяться. Інші HTTPException делегуються штатному FastAPI handler. Реєстрація — у `create_app`.

Після патча пряма проба без lifespan, exit **0**: status **405**, `Allow: GET`, `Cache-Control: no-store`, `Content-Type: application/json`, нормативний JSON вище. `typing.get_type_hints(handle_http_exception)` успішно обчислено.

## ERR-METHOD_NOT_ALLOWED — PASS

Node prefix: `tests/api/test_http_errors.py::test_method_not_allowed_envelope_and_allow`.

| Parameter suffix | Request | Allow |
|---|---|---|
| `[PUT-/health-allowed0]` | PUT /health | GET |
| `[PUT-/api/v1/internships-allowed1]` | PUT /api/v1/internships | GET |
| `[GET-/api/v1/auth/login-allowed2]` | GET /api/v1/auth/login | POST |
| `[PUT-/api/v1/companies/me/internships/1/candidates-allowed3]` | PUT API-22 | GET |
| `[GET-/api/v1/companies/me/internships/1/candidates/APP-000001/status-commands-allowed4]` | GET API-23 | POST |

Кожен тест перевіряє точний JSON, 405, Allow, no-store та відсутність створення SQLite. Параметризовані node IDs утворюються додаванням suffix до prefix.

## ERR-P03 — PASS у погодженому API-17 сценарії

Node: `tests/api/test_http_errors.py::test_err_p03_foreign_and_missing_patch_have_identical_envelopes`.

Автентифікована Company робить PATCH чужої існуючої Internship та відсутньої Internship з однаковим невалідним `{"places":true}`. Обидві відповіді — 404, byte-identical `{"code":"NOT_FOUND","message":"Ресурс не знайдено"}`, no-store. Scoped lookup передує business validation; internship rows і history незмінні. Невалідні identifiers — інший сценарій, універсальний 404 для них не заявляється.

## API-22 / API-23 Swagger/OpenAPI — PASS

Node: `tests/api/test_http_errors.py::test_api22_api23_openapi_candidate_projection_has_exactly_seven_fields`.

Перевірено `/openapi.json`, operation IDs `listCandidates` / `commandCandidate`, response schema references, обидві колекції `candidates` і `withdrawn_history`, properties/required та `additionalProperties: false`. Рівно сім полів:

`full_name`, `application_reference`, `application_status`, `skills`, `interests`, `contact_email`, `phone_number`.

`/docs` повертає Swagger UI з посиланням на `/openapi.json`. Це автоматизована перевірка HTML та схеми, не ручна браузерна демонстрація. Фактичні response projections також перевіряються наявними `tests/api/test_candidates.py` та `tests/api/test_candidate_status.py` у цільовому прогоні.

## Safety review та виконані перевірки

Зміни переглянуто до запуску. Нові тести використовують TestClient in-process, `tmp_path`, синтетичні fixtures; без зовнішньої мережі, subprocess, секретів та робочої БД. Production handler не виконує DB operations. Наявний suite використовує ізольовані тестові БД. Новий файл тестів переглянуто окремо від tracked diff.

Середовище: macOS arm64, Python **3.14.10**, SQLite **3.54.1**, 31 пакет із незміненого `requirements-lock.txt`; uv dependency check — compatible, exit **0**. Python встановлено ізольовано; системний Python не змінено.

| Команда з кореня repo | Результат | Exit |
|---|---|---|
| `.venv/bin/python -m pytest -q tests/api/test_http_errors.py` до production-патча | 5 failed, 8 passed, 1 warning, 0.85s | 1 |
| `.venv/bin/python -m pytest -q tests/api/test_http_errors.py tests/api/test_health.py tests/api/test_auth.py tests/api/test_rbac.py tests/api/test_candidates.py tests/api/test_candidate_status.py tests/api/test_internships.py` | 121 passed, 1 warning, 16.57s | 0 |
| `.venv/bin/python -m pytest -q` | 322 passed, 1 warning, 57.84s | 0 |
| `.venv/bin/python -m ruff check app tests --select E4,E7,E9,F,I` | All checks passed | 0 |
| `git diff --check` | PASS | 0 |
| `git diff --no-index --check /dev/null tests/api/test_http_errors.py` | Без whitespace diagnostics; exit 1 означає відмінність нового файла від /dev/null | 1 |
| `git diff --no-index --check /dev/null docs/evidence/team/hlib-http-errors.md` | Без whitespace diagnostics; exit 1 означає відмінність нового файла від /dev/null | 1 |
| Окрема Python-перевірка двох нових файлів: trailing whitespace, conflict markers, final newline | PASS | 0 |

Нових тестових cases: **13** (5 method + 6 fallback statuses + ERR-P03 + OpenAPI). Node prefix fallback: `tests/api/test_http_errors.py::test_other_framework_http_errors_keep_default_handler`, suffixes `[401]`, `[403]`, `[404]`, `[409]`, `[422]`, `[500]`. Перевіряються status/body/custom headers штатного handler і незмінений unmatched-route 404; новий контракт для unmatched routes не вводиться. Доменно-рольові помилки покриті існуючими тестами auth/RBAC, internships і candidate commands.

Warning: існуючий `StarletteDeprecationWarning` щодо httpx TestClient; заради цього patch залежності не оновлювалися. До базового повного suite у цьому середовищі не запускали: before підтверджено прямою пробою та red regression tests.

Первинна реалізація: одна. Автоматичних repair iterations після реалізації: **0**. Очікуване падіння red tests до патча не є repair iteration.

## AI usage, внесок Гліба та незалежне рев'ю

Codex виконав AI-assisted підготовку, аналіз контракту, відтворення, реалізацію, написання тестів, локальні перевірки та цей звіт. Це не самостійно написаний Глібом код і не незалежне Code Review.

Підтверджений внесок людини в цьому чаті: надання завдання, дозвіл підготовки середовища, явне погодження плану/AC/allowlist і доручення реалізації. Ідентичність користувача окремо не перевірялася. Самостійний запуск тестів Глібом, ручне рев'ю diff та фінальне приймання не підтверджено; їх не приписано.

Незалежне Code Review і людське приймання — **PENDING**. Окреме погодження commit/push отримано; воно не є погодженням merge або незалежним рев'ю.
