### A01 — Independent Human Code Review

Рев'юер: Варченко Микола.

Дата проведення: 06.12.2026

Baseline SHA: `94b86ff0bd85e91a01371e418e21dcb61ee42661`

AI-draft SHA: `e015405` (тег `lab02-ai-draft`)

Версія Python: первинний прогін — `Python 3.13.5`; повторна перевірка (Addendum) — `Python 3.14.10` (чисте середовище `.venv314`, узгоджений baseline проєкту).

---

### Частина 1. Первинний звіт рев'ю (перевірка на Python 3.13.5)

#### Результати первинних перевірок

- Повний pytest: `1 warning, 9 errors in 0.79s` (exit code 2 — помилка збору тестів `TypeError: 'function' object is not subscriptable` у `app/services/internships.py:267`)[cite: 6].
- Цільовий pytest: `1 warning, 1 error in 1.56s` (exit code 2 — `tests/api/test_application_status.py` не зібрався через ту саму помилку імпорту `app.api.internships`; виконання `tests/repository/test_application_tx.py` перервано під час collection)[cite: 5].
- Ruff: `All checks passed!` (exit code 0)[cite: 5].
- Git diff --check: вивід порожній, пробільних діагностик немає (exit code 0)[cite: 5].
- Git status: чистий стан у detached HEAD на `e015405`; у diff змінено рівно 5 дозволених файлів (`481 insertions(+), 22 deletions(-)`)[cite: 3, 4].

#### Первинна матриця рев'ю (до повторного прогону на Python 3.14)

| ID | Статус (Python 3.13) | Коментар або доказ |
|---|---|---|
| R01 | PARTIAL | Логіка маршруту `POST /api/v1/students/me/applications/{reference}/status-commands` (`API-13`) та `ApplicationService.submit` реалізована коректно, але фактичне виконання API-тестів заблоковано помилкою імпорту під час запуску `pytest`[cite: 4, 7]. |
| R02 | PASS | Перевірено в коді: використовується `HTTPBearer(auto_error=False)`, `require_roles(auth, "Student")` на рівні роутера та повторна перевірка активної сесії й ролі `Student` усередині write-транзакції (`app/services/applications.py:68-70`)[cite: 7]. |
| R03 | PASS | Перевірено в коді: перевіряється належність заявки поточному студенту до валідації запиту (`check_owned` → 404) і повторно всередині транзакції (`find_owned_application` та `WHERE ... AND student_id = ?`)[cite: 7]. |
| R04 | PARTIAL | Пріоритети помилок 401 → 403 → 404 → 422 → 409 та коди (`AUTH_REQUIRED`, `ROLE_FORBIDDEN`, `NOT_FOUND`, `VALIDATION_ERROR`, `STALE_STATE`, `STATE_CONFLICT`, `APPLY_*`) відповідають `api-contract.md` §5, але runtime-перевірка заблокована падінням `pytest` collection[cite: 4, 7]. |
| R05 | PASS | `StudentApplicationStatusCommand` вимагає `expected_status` (`strict=True, extra="forbid"`), а `submit` звіряє актуальний статус у транзакції та повертає `409 STALE_STATE` без мутацій[cite: 7]. |
| R06 | PASS | У `ApplicationService.submit` перевіряються видимість/статус практики (`find_visible`), включний дедлайн за `Europe/Kyiv` (`deadline_expired`) та відсутність іншої блокувальної заявки з виключенням поточного `Draft` (`exclude_id=current["id"]`)[cite: 7]. |
| R07 | PASS | SQL-запит `submit_draft` оновлює існуючий рядок за `id` та `student_id` без зміни `id` і генерованого `reference`[cite: 7]. |
| R08 | PASS | `submitted_at` і `updated_at` встановлюються один раз при переході `Draft -> Submitted` за умови `status = 'Draft' AND submitted_at IS NULL`; повторний запит повертає `409 STALE_STATE` без зміни полів[cite: 7]. |
| R09 | PARTIAL | Написано коректні конкурентні тести (`test_concurrent_submit_commits_once`, `test_concurrent_close_and_submit_preserve_committed_order` з `Barrier` та `ThreadPoolExecutor`), проте вони не виконалися через помилку collection[cite: 4, 7]. |
| R10 | PASS | Оновлення статусу (`submit_draft`) та додавання події історії (`insert_application_event(..., "Draft", "Submitted", ...)`) виконуються в межах однієї write-транзакції `self._auth._write()`[cite: 7]. |
| R11 | PARTIAL | Додано тест `test_history_failure_rolls_back_submit` із тригером `RAISE(ABORT, ...)` на `application_status_history` та перевіркою повернення `500 INTERNAL_ERROR` без витоку тексту SQL-помилки, але фактичний запуск тесту заблокований[cite: 4, 7]. |
| R12 | PARTIAL | Додано тест `test_unknown_commit_does_not_repeat_submit`, який перевіряє `500 COMMIT_OUTCOME_UNKNOWN` та одноразовий виклик `commit` без автоматичного повтору; повний сценарій `REC-SU` залежить від `API-11` (підзріз `M10`)[cite: 1, 4, 7]. |
| R13 | PARTIAL | Тести у `tests/api/test_application_status.py` та `tests/repository/test_application_tx.py` ізольовані через `tmp_path`, покривають позитивні, негативні, граничні та конкурентні сценарії, але не виконані через помилку імпорту[cite: 4, 7]. |
| R14 | PARTIAL | Чіткий поділ `API / Service / Data`, параметризований SQL, акуратне повторне використання `_representation`; є дрібне зауваження щодо імпорту приватних хелперів між роутерами (`app.api.internships`)[cite: 7]. |
| R15 | PASS | Перевірено через `git diff --stat`: змінено лише 5 дозволених файлів підзрізу `M09/A01`; `SKILL.md`, `slices.md`, `docs/`, `lb1/`, `requirements-lock.txt` та докази `M07` не змінювалися[cite: 1, 4]. |

#### Виявлені зауваження

- **Ідентифікатор:** `REV-A01-01`
  - **Рівень критичності:** Critical у Python 3.13 (після перевірки на Python 3.14 знижено до **Minor / Compatibility**)
  - **Файл та рядок:** `app/services/internships.py:267` (проявляється транзитивно при імпорті з `app/api/applications.py:16`)
  - **Опис проблеми:** У середовищі Python 3.13 під час запуску `pytest` падає помилка `TypeError: 'function' object is not subscriptable` на рядку `def moderation_queue(self, digest: bytes) -> list[dict[str, object]]:`. Всередині класу `InternshipService` оголошено метод із назвою `list`, який затінює вбудований тип Python `list` в анотаціях типів методів, оголошених нижче в цьому ж класі (у Python 3.13 без `from __future__ import annotations` анотації обчислюються під час визначення класу, тоді як у Python 3.14 працює відкладене обчислення анотацій за PEP 649).
  - **Нормативне обґрунтування:** Ризик сумісності між версіями Python та чистота коду (`docs/architecture.md`).
  - **Запропоноване виправлення:** В окремому патчі після рев'ю додати `from __future__ import annotations` на початок `app/services/internships.py` (або перейменувати внутрішній метод класу `InternshipService.list` / використати `builtins.list`).[cite: 4, 7]

- **Ідентифікатор:** `REV-A01-02`
  - **Рівень критичності:** Minor
  - **Файл та рядок:** `app/api/applications.py:16`
  - **Опис проблеми:** Роутер `applications.py` імпортує приватні утиліти (`_not_found`, `_positive_id`, `_request_body`) напряму з іншого доменного роутера `app.api.internships`. Це створює зайву зв'язаність між модулями API-шару.
  - **Нормативне обґрунтування:** `docs/architecture.md` §3 (модульність API-шару та уникнення зайвих залежностей між суміжними модулями).
  - **Запропоноване виправлення:** Винести спільні HTTP-хелпери (`_not_found`, `_positive_id`, `_request_body`) у спільний модуль (наприклад, `app/api/errors.py` або `app/api/dependencies.py`).[cite: 7]

#### Рекомендації для Skill v1

1. У `.agents/skills/internship-slice/SKILL.md` (крок 7 або «Заборони та інваріанти») додати правило: спільні HTTP/валідаційні хелпери не імпортувати з приватних функцій сусідніх роутерів (`app/api/*.py`), а виносити в спільні модулі (`errors.py` / `dependencies.py`).
2. Уточнити в процедурі запуску перевірок (`SKILL.md` крок 10), що агент має фіксувати в підсумку exact `pytest` output не лише при падінні окремого тесту, а й при помилці на етапі `collection` (`Interrupted: N errors during collection`), не вважаючи такий прогін успішним.

---

### Частина 2. Доповнення до рев'ю (Addendum — повторна перевірка на Python 3.14.10)

Перевірюваний тег / SHA: `lab02-ai-draft` (`e015405`, без змін)[cite: 3, 10]

Середовище: чисте віртуальне середовище `.venv314` (`Python 3.14.10`, залежності встановлено з `requirements-lock.txt`)[cite: 10].

#### Результати повторного запуску перевірок на Python 3.14

- **Цільовий pytest** (`tests/api/test_application_status.py`, `tests/repository/test_application_tx.py`): `14 passed, 1 warning in 4.57s` (exit code 0)[cite: 11].
- **Повний pytest**: `175 passed, 1 warning in 39.54s` (exit code 0)[cite: 11].
- **Ruff** (`app tests --select E4,E7,E9,F,I`): `All checks passed!` (exit code 0)[cite: 11].

#### Оновлені статуси у матриці рев'ю (за результатами прогону на Python 3.14)

Завдяки відкладеному обчисленню анотацій у Python 3.14 (PEP 649) помилка `TypeError` на етапі `pytest collection` не відтворюється. Усі критерії, які в первинній матриці мали статус `PARTIAL` через блокування запуску тестів, підтверджено на практиці[cite: 11]:

| ID | Оновлений статус (Python 3.14) | Підтвердження / доказ |
|---|---|---|
| R01 | PASS | Цільові та повні тести проходять без помилок (`14 passed`, `175 passed`), контракт `API-13` підтверджено[cite: 11]. |
| R04 | PASS | Тест `test_access_validation_and_state_priority` виконано успішно; пріоритети 401 → 403 → 404 → 422 → 409 підтверджено[cite: 7, 11]. |
| R09 | PASS | Конкурентні тести `test_concurrent_submit_commits_once` та `test_concurrent_close_and_submit_preserve_committed_order` виконано успішно[cite: 7, 11]. |
| R11 | PASS | Тест `test_history_failure_rolls_back_submit` виконано успішно; відкат транзакції та `500 INTERNAL_ERROR` без витоку деталей підтверджено[cite: 7, 11]. |
| R12 | PASS | Тест `test_unknown_commit_does_not_repeat_submit` виконано успішно (`500 COMMIT_OUTCOME_UNKNOWN`, одноразовий `commit`); повний сценарій `REC-SU` очікує `API-11` (`M10`)[cite: 1, 7, 11]. |
| R13 | PASS | Усі 14 тестів у `tests/api/test_application_status.py` та `tests/repository/test_application_tx.py` виконано успішно[cite: 11]. |
| R14 | PARTIAL | Без змін (залишаються відкритими мінорні зауваження `REV-A01-01` та `REV-A01-02`). |

---

### Підсумкове рішення

**CHANGES REQUESTED** — необхідні погоджені виправлення.

**Обґрунтування:** Повторна перевірка на узгодженому середовищі Python 3.14 підтвердила повну функціональну, транзакційну та конкурентну коректність AI-патча `lab02-ai-draft` (`e015405`) — усі `175` тестів проєкту та перевірка `ruff` проходять без зауважень[cite: 11]. Статус **`CHANGES REQUESTED`** зберігається виключно в частині погодженого окремого патча для усунення двох мінорних зауважень (`REV-A01-01` щодо сумісності анотацій при затіненні `list` та `REV-A01-02` щодо імпорту приватних хелперів між роутерами)[cite: 1], після чого патч готовий до фінального приймання.

### Підтвердження незалежності

Перевірку виконано самостійно на незміненому тегу `lab02-ai-draft` (`e015405`) у двох ізольованих середовищах (`Python 3.13.5` та чистому `.venv314` на `Python 3.14.10`) із використанням `pytest` та `ruff` без модифікації коду, тестів чи Git-історії[cite: 1, 3, 10, 11].