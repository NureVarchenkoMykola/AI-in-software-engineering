### A01 — Independent Human Code Review

Рев'юер: Варченко Микола.

Дата проведення: 06.12.2026

Baseline SHA: `94b86ff0bd85e91a01371e418e21dcb61ee42661`

AI-draft SHA: `e015405` (тег `lab02-ai-draft`)

Версія Python: `Python 3.13.5` (локальне середовище рев'юера)

### Результати перевірок

- Повний pytest: `1 warning, 9 errors in 0.79s` (exit code 2 — помилка збору тестів `TypeError: 'function' object is not subscriptable` у `app/services/internships.py:267`).
- Цільовий pytest: `1 warning, 1 error in 1.56s` (exit code 2 — `tests/api/test_application_status.py` не зібрався через ту саму помилку імпорту `app.api.internships`; виконання `tests/repository/test_application_tx.py` перервано під час collection).
- Ruff: `All checks passed!` (exit code 0).
- Git diff --check: вивід порожній, пробільних діагностик немає (exit code 0).
- Git status: чистий стан у detached HEAD на `e015405`; у diff змінено рівно 5 дозволених файлів (`481 insertions(+), 22 deletions(-)`).

### Матриця рев'ю

| ID | Статус | Коментар або доказ |
|---|---|---|
| R01 | PARTIAL | Логіка маршруту `POST /api/v1/students/me/applications/{reference}/status-commands` (`API-13`) та `ApplicationService.submit` реалізована коректно, але фактичне виконання API-тестів заблоковано помилкою імпорту під час запуску `pytest`. |
| R02 | PASS | Перевірено в коді: використовується `HTTPBearer(auto_error=False)`, `require_roles(auth, "Student")` на рівні роутера та повторна перевірка активної сесії й ролі `Student` усередині write-транзакції (`app/services/applications.py:68-70`). |
| R03 | PASS | Перевірено в коді: перевіряється належність заявки поточному студенту до валідації запиту (`check_owned` → 404) і повторно всередині транзакції (`find_owned_application` та `WHERE ... AND student_id = ?`). |
| R04 | PARTIAL | Пріоритети помилок 401 → 403 → 404 → 422 → 409 та коди (`AUTH_REQUIRED`, `ROLE_FORBIDDEN`, `NOT_FOUND`, `VALIDATION_ERROR`, `STALE_STATE`, `STATE_CONFLICT`, `APPLY_*`) відповідають `api-contract.md` §5, але runtime-перевірка заблокована падінням `pytest` collection. |
| R05 | PASS | `StudentApplicationStatusCommand` вимагає `expected_status` (`strict=True, extra="forbid"`), а `submit` звіряє актуальний статус у транзакції та повертає `409 STALE_STATE` без мутацій. |
| R06 | PASS | У `ApplicationService.submit` перевіряються видимість/статус практики (`find_visible`), включний дедлайн за `Europe/Kyiv` (`deadline_expired`) та відсутність іншої блокувальної заявки з виключенням поточного `Draft` (`exclude_id=current["id"]`). |
| R07 | PASS | SQL-запит `submit_draft` оновлює існуючий рядок за `id` та `student_id` без зміни `id` і генерованого `reference`. |
| R08 | PASS | `submitted_at` і `updated_at` встановлюються один раз при переході `Draft -> Submitted` за умови `status = 'Draft' AND submitted_at IS NULL`; повторний запит повертає `409 STALE_STATE` без зміни полів. |
| R09 | PARTIAL | Написано коректні конкурентні тести (`test_concurrent_submit_commits_once`, `test_concurrent_close_and_submit_preserve_committed_order` з `Barrier` та `ThreadPoolExecutor`), проте вони не виконалися через помилку collection. |
| R10 | PASS | Оновлення статусу (`submit_draft`) та додавання події історії (`insert_application_event(..., "Draft", "Submitted", ...)`) виконуються в межах однієї write-транзакції `self._auth._write()`. |
| R11 | PARTIAL | Додано тест `test_history_failure_rolls_back_submit` із тригером `RAISE(ABORT, ...)` на `application_status_history` та перевіркою повернення `500 INTERNAL_ERROR` без витоку тексту SQL-помилки, але фактичний запуск тесту заблокований. |
| R12 | PARTIAL | Додано тест `test_unknown_commit_does_not_repeat_submit`, який перевіряє `500 COMMIT_OUTCOME_UNKNOWN` та одноразовий виклик `commit` без автоматичного повтору; повний сценарій `REC-SU` залежить від `API-11` (підзріз `M10`). |
| R13 | PARTIAL | Тести у `tests/api/test_application_status.py` та `tests/repository/test_application_tx.py` ізольовані через `tmp_path`, покривають позитивні, негативні, граничні та конкурентні сценарії, але не виконані через помилку імпорту. |
| R14 | PARTIAL | Чіткий поділ `API / Service / Data`, параметризований SQL, акуратне повторне використання `_representation`; є дрібне зауваження щодо імпорту приватних хелперів між роутерами (`app.api.internships`). |
| R15 | PASS | Перевірено через `git diff --stat`: змінено лише 5 дозволених файлів підзрізу `M09/A01`; `SKILL.md`, `slices.md`, `docs/`, `lb1/`, `requirements-lock.txt` та докази `M07` не змінювалися. |

### Виявлені зауваження

- **Ідентифікатор:** `REV-A01-01`
  - **Рівень критичності:** Critical (блокує запуск тестів і застосунку)
  - **Файл та рядок:** `app/services/internships.py:267` (проявляється транзитивно при імпорті з `app/api/applications.py:16`)
  - **Опис проблеми:** Під час запуску `pytest` падає помилка `TypeError: 'function' object is not subscriptable` на рядку `def moderation_queue(self, digest: bytes) -> list[dict[str, object]]:`. Всередині класу `InternshipService` оголошено метод із назвою `list`, який затінює вбудований тип Python `list` в анотаціях типів методів, оголошених нижче в цьому ж класі (у Python 3.13/3.14 без `from __future__ import annotations` анотації обчислюються під час визначення класу).
  - **Нормативне обґрунтування:** Порушує працездатність REST-сервісу та вимогу проходження автоматизованих тестів (`LR1-NFR-01`, критерії приймання `M09`).
  - **Запропоноване виправлення:** В окремому патчі після ревью додати `from __future__ import annotations` на початок `app/services/internships.py` (або перейменувати внутрішній метод класу `InternshipService.list` / використати `builtins.list`), після чого перезапустити повний `pytest`.

- **Ідентифікатор:** `REV-A01-02`
  - **Рівень критичності:** Minor
  - **Файл та рядок:** `app/api/applications.py:16`
  - **Опис проблеми:** Роутер `applications.py` імпортує приватні утиліти (`_not_found`, `_positive_id`, `_request_body`) напряму з іншого доменного роутера `app.api.internships`. Це створює зайву зв'язаність між модулями API-шару.
  - **Нормативне обґрунтування:** `docs/architecture.md` §3 (модульність API-шару та уникнення зайвих залежностей між суміжними модулями).
  - **Запропоноване виправлення:** Винести спільні HTTP-хелпери (`_not_found`, `_positive_id`, `_request_body`) у спільний модуль (наприклад, `app/api/errors.py` або `app/api/dependencies.py`).

### Рекомендації для Skill v1

1. У `.agents/skills/internship-slice/SKILL.md` (крок 7 або «Заборони та інваріанти») додати правило: спільні HTTP/валідаційні хелпери не імпортувати з приватних функцій сусідніх роутерів (`app/api/*.py`), а виносити в спільні модулі (`errors.py` / `dependencies.py`).
2. Уточнити в процедурі запуску перевірок (`SKILL.md` крок 10), що агент має фіксувати в підсумку exact `pytest` output не лише при падінні окремого тесту, а й при помилці на етапі `collection` (`Interrupted: N errors during collection`), не вважаючи такий прогін успішним.

### Підсумкове рішення

**CHANGES REQUESTED** — необхідні виправлення.

**Обґрунтування:** Код самого переходу `Draft -> Submitted` у межах 5 файлів `M09/A01` реалізовано якісно та відповідно до специфікації `API-13` і `TX-04`. Проте через транзитивний імпорт із `app.api.internships` проявився блокуючий дефект затінення вбудованого типу `list` у `app/services/internships.py:267`, через який усі API-тести падають під час збору (`9 errors during collection`). Після виправлення цього дефекту окремим комітом (зі збереженням незмінного тегу `lab02-ai-draft`) та зеленого прогону `pytest` патч можна приймати.

### Підтвердження незалежності

Перевірку виконано самостійно на тегу `lab02-ai-draft` (`e015405`) у локальному середовищі `Python 3.13.5` із використанням `pytest` та `ruff` без модифікації коду, тестів чи Git-історії. Через помилку на етапі `pytest collection` фактичне виконання тестових функцій у `tests/api/test_application_status.py` та `tests/repository/test_application_tx.py` залишилося невиконаним до усунення дефекту `REV-A01-01`.