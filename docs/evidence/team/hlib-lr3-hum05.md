# LR3-HUM-05 — Calendar Boundaries and Internship Deadline

- Учасник: Тимбота Гліб.
- Робоча гілка: `lab03/hlib-tests`.
- Base commit: `7e5031eb276454a5a95c26212c1925846ba9ac9b`.
- Дата виконання: 2026-12-11.
- Тип внеску: два нові тестові сценарії, три pytest cases; production code і спільні fixtures не змінено.
- Користувач підтвердив план і нормативне очікування успішного Send після deadline у чаті. Реалізацію підготовлено за допомогою Codex; це не незалежне людське рев'ю.

## Нормативні джерела та очікування

Джерела за base commit: `docs/requirements.md` §6.1.2, DT-09, §6.2.4/I01; `docs/api-contract.md` §1, §3.1, API-07/08/09/13/15/17/18; `docs/traceability.csv`.

Deadline — точна календарна дата `YYYY-MM-DD`, без часу, з календарною перевіркою високосного року. У григоріанському календарі 2028 є високосним, 2027 — ні. Включна межа deadline — початок наступної локальної доби Europe/Kyiv, не довільні +24 години UTC. Requirements §6.1.2 прямо встановлює: «Не нав’язувати майбутню дату Internship Deadline». TR-0246 прямо містить `past date allowed for Draft/Send`.

| Частина | Очікування | FR / AC | TR / API | Рішення |
| --- | --- | --- | --- | --- |
| A: 2028-02-29 | POST 201, PATCH 200; точна дата у відповіді, GET і SQLite | FR-16/17; AC-07.7 | TR-0246 (DT-09), TR-0050; API-15/17 | Новий позитивний case |
| A: 2027-02-29 | POST/PATCH 422 VALIDATION_ERROR; таблиці Internship та history незмінні | FR-16/17; AC-07.7 | TR-0246, TR-0050; API-15/17 | Негативна половина обов'язкової точної пари |
| B: Send після deadline | 200; Draft → Pending Review; revision +1; одна history; бізнес-поля збережено | FR-17; AC-07.3/07.7 | TR-0046, TR-0050, TR-0246; API-18 | Новий часовий сценарій |
| C: Published після deadline | Видима в catalogue; deadline_expired=true; Student can_apply=false / DEADLINE_EXPIRED; автоматичний Close не передбачено | FR-06; AC-02.4 | TR-0014, TR-0246; API-07/08 | Зберегти наявне покриття |
| Application create/Submit після deadline | 409 APPLY_EXPIRED; Application Draft/history незмінні | FR-09/12/20; AC-04.2/05.6 | TR-0247 (DT-10); API-09/13 | Нових дублів не додавати |

TR-0246 описує Send, хоча його API cell містить API-07/15/17; точний API-18 додатково підтверджують TR-0046/TR-0050 і контракт. Не приписуємо відсутній ID цьому рядку CSV.

Початкове формулювання B про відмову і незмінність Internship Draft суперечить нормативним джерелам. Узгоджене очікування — успіх. `APPLY_EXPIRED` стосується Student Application, а не Send Internship на модерацію.

## Аналіз T0+AI та мінімальність

Переглянуто календарні згадки в усіх tests/*.py, відповідні тести Internship, moderation, catalogue, application create/status/resume/save, clock і fixtures; також `reports/lr3/t-ai-review.csv`, `test-gap-matrix.csv` та збережені звіти T0+AI.

T_AI містить тільки:
- AI-01: `tests/api/test_profile.py::test_rejected_phone_only_patch_preserves_initial_profile`;
- AI-02: `tests/api/test_internships.py::test_draft_title_preserves_ascii_apostrophe_in_response_and_storage`;
- AI-03: `tests/api/test_catalogue.py::test_direction_filter_alone_matches_only_normalized_exact_value`.

Нові сценарії їх не повторюють. Рядок H-05 матриці пробілів уже вказує відсутність точної пари 2028/2027 та дозволений Send з минулим deadline.

Наявні докази:
- `tests/api/test_internships.py::test_invalid_create_and_patch_do_not_change_database` перевіряє 2026-02-29 та blank. Новий негативний case близький за механікою, але включений лише як друга половина прямо заданої пари; основна нова цінність A — прийняття високосної дати.
- `tests/api/test_moderation.py::test_send_queue_rejection_and_resubmission` перевіряє звичайний Send, без перетину deadline.
- C достатньо покрито `tests/api/test_catalogue.py::test_deadline_is_inclusive_until_kyiv_midnight` (перехід через межу) разом із `tests/api/test_catalogue.py::test_catalogue_status_projection_role_and_order` (Published expired залишається у списку зі статусом Published). Новий C не створено.
- Availability/priorities: `tests/api/test_catalogue.py::test_apply_reason_precedence_with_persisted_applications`.
- Create/Submit guards: `tests/api/test_applications.py::test_deadline_and_state_precedence`, `tests/api/test_application_status.py::test_submit_after_kyiv_deadline_leaves_draft_unchanged`.
- Resume availability: `tests/api/test_application_resume.py::test_resume_preserves_draft_and_returns_eligibility` з параметрами expired/closed.

## Реалізація і керований час

Змінено лише:
1. `tests/api/test_internships.py` — `test_calendar_leap_day_create_and_patch`, два параметри.
2. `tests/api/test_moderation.py` — `test_send_for_review_after_deadline_succeeds`.
3. Цей доказовий звіт.

Нові node IDs:
- `tests/api/test_internships.py::test_calendar_leap_day_create_and_patch[leap-day-accepted]`;
- `tests/api/test_internships.py::test_calendar_leap_day_create_and_patch[non-leap-day-rejected]`;
- `tests/api/test_moderation.py::test_send_for_review_after_deadline_succeeds`.

A використовує `management`: Clock(lambda: wall[0]), START = 2026-12-04T00:00:00Z. Обидві досліджувані дати попереду; прийняття 2028 не змішується з простроченням.

B використовує `review_app` з таким самим START. Deadline 2026-12-04 ще чинний при створенні (до кінця київського дня). Годинник переводиться на 2026-12-04T22:00:00Z = 2026-12-05 00:00 Europe/Kyiv, точний перший прострочений момент. Віддаленість межі — 22 години, тому 24-годинні сесії Company і Moderator не завершуються. Fixture синхронізує auth.monotonic з wall, усуваючи сторонній CLOCK_UNSAFE. Перевіряється повний persisted row з дозволеними змінами status/revision/updated_at, точна history та потрапляння до moderation queue.

`datetime.now()` не додано; fixtures не змінено. Тестові SQLite БД створюються тільки в tmp_path. Тести не звертаються до мережі, production DB або зовнішніх сервісів.

## Перевірки

Інтерпретатор: Python 3.14.10; SQLite 3.54.1; pytest 9.2.0; FastAPI 0.165.1; Starlette 1.10.0; httpx 0.29.0; Pydantic 2.14.4. Використано наявне локальне virtualenv; залежності не встановлювались. Це локальна перевірка, не підтвердження повного збігу environment з requirements-lr3-lock.txt.

Команда нових випадків:
```text
python -m pytest -q tests/api/test_internships.py::test_calendar_leap_day_create_and_patch tests/api/test_moderation.py::test_send_for_review_after_deadline_succeeds
```
Результат: **PASS — 3 passed, 1 warning in 1.92s**, exit 0. Виправлення після запуску не знадобились.

Команда пов'язаних модулів:
```text
python -m pytest -q tests/api/test_internships.py tests/api/test_moderation.py tests/api/test_catalogue.py tests/api/test_applications.py tests/api/test_application_status.py tests/api/test_application_resume.py tests/api/test_application_save.py
```
Результат: **PASS — 87 passed, 1 warning in 41.28s**, exit 0. Включає три нові cases; виправлень після запуску не було.

Попередження: StarletteDeprecationWarning щодо httpx у TestClient. Не є помилкою календарного сценарію. Bandit/Ruff не запускались: окреме завдання; security findings не виправлялись. Повний suite не запускався, загального PASS всього репозиторію не заявлено.

## Межі та особисте приймання

- Цей внесок перевіряє API/SQLite, не UI.
- Користувач окремо доручив створити commit із цими тестами та звітом і опублікувати `lab03/hlib-tests` на GitHub. Внесок опубліковано в [PR #5](https://github.com/NureVarchenkoMykola/AI-in-software-engineering/pull/5) до `lab03/integration`; злиття не виконується в межах цього внеску.
- Власний HUM-05 особисто прийнято Глібом 2026-12-13; підтверджено нормативне очікування успішного Send Internship після deadline.
- Розуміння та прийняття підготовленого пояснення HUM-02 Миколи: **PERSONALLY CONFIRMED** Глібом 2026-12-13. Окремий усний виступ перед викладачем цим записом не засвідчується.


## Повторна перевірка після узгодження PR #5

2026-12-11: до `lab03/hlib-tests` інтегровано `lab03/integration` на commit `1b597fbe18697f2c35bbac66324077cccd68d178`. Конфлікт у кінці `tests/api/test_moderation.py` усунуто збереженням обох незалежних додавань: `test_send_for_review_after_deadline_succeeds` (HUM-05) і `test_allowed_actions_follow_internship_lifecycle` (HUM-01). AST-порівняння підтвердило незмінність усіх функцій обох батьківських версій; маркерів конфлікту немає.

Повторено наведену вище команду семи пов'язаних API-модулів: **PASS — 88 passed, 1 warning in 43.43s**, exit 0. Додатковий case — інтегрований HUM-01. Попередження те саме StarletteDeprecationWarning. `git diff --cached --check` пройдено. Production code та fixtures не змінено; Bandit/Ruff і повний suite не запускалися. PR #5 залишається призначеним для людського рев'ю, не автоматичного merge.


## Взаємне пояснення HUM-02 Миколи — Stale Approve Protection

### Автор, джерела та нормативне правило

- Автор тесту: Варченко Микола; учасник, відповідальний за пояснення: Тимбота Гліб.
- Опублікована гілка: `lab03/mykola-tests`.
- Перевірений SHA: `a30110de91a5c0c09b6cd207bdc98bfab1f140d3`.
- Node ID: `tests/api/test_moderation.py::test_stale_approve_preserves_current_pending_review`.
- [Код на перевіреному SHA](https://github.com/NureVarchenkoMykola/AI-in-software-engineering/blob/a30110de91a5c0c09b6cd207bdc98bfab1f140d3/tests/api/test_moderation.py).
- [Звіт автора](https://github.com/NureVarchenkoMykola/AI-in-software-engineering/blob/a30110de91a5c0c09b6cd207bdc98bfab1f140d3/docs/evidence/team/mykola-lr3-hum02.md).
- FR-19, AC-07.12, TR-0055 (TC-AC-07.12-API), TR-0269 (MOD-03), API-21: `POST /api/v1/moderation/internships/{internship_id}/commands`.

Норма: Approve/Reject повинні стосуватися актуальної редакції Pending Review. Команда з попередньою, фактично наявною редакцією повертає **409 STALE_REVIEW**, без змін поточного запису й історії. Тут номер 1 справді існував; це не випадок невідомої редакції (404) чи невалідного запиту (422).

### Пояснення простими словами

Модератор міг залишити відкритою стару вкладку. Поки він її не оновлював, компанія отримала відмову, виправила стажировку й відправила її повторно. Система не повинна дозволити опублікувати нову версію натисканням старої кнопки Approve. Номер review_revision дозволяє відрізнити ці цикли.

### Передумови та кроки

Використано `review_app`: ізольована SQLite БД у tmp_path, API-клієнт, сесії Company та Moderator, керований Clock із узгодженим monotonic. `FULL` забезпечує валідні обов'язкові поля; час просувається на секунди, не створюючи додаткової причини відмови.

1. Компанія створює повний Draft і надсилає на модерацію: Pending Review, revision 1.
2. Модератор відхиляє редакцію 1 з валідним коментарем.
3. Компанія змінює `places` на 3. Це реальне виправлення відносно rejected snapshot, потрібне для повторного Send.
4. Повторний Send створює Pending Review з revision 2; GET підтверджує нові дані.
5. Зберігається знімок повного рядка Internship та його history, а також поточне API-представлення.
6. Approve передає стару revision 1: очікуються 409 STALE_REVIEW і повна незмінність знімків.
7. Approve передає актуальну revision 2: очікуються 200, Published і рівно одна нова подія історії.

### Навіщо потрібні ключові assertions

| Перевірка | Що доводить |
| --- | --- |
| HTTP 200 та очікувані статуси після Send/Reject/PATCH/resubmit | Передумови справді створені через API; помилка підготовки не маскується під stale guard |
| `old_revision == 1` | Стара редакція існувала, а не вигадана для запиту |
| `current_revision == old_revision + 1`, Pending Review, `places == 3` | Новий цикл стосується фактично виправленої стажировки |
| Поточний persisted status/revision та `len(before[1]) == 4` | До stale-запиту є чотири події: створення Draft, перший Send, Reject, повторний Send; PATCH не створює status history |
| `stale.status_code == 409` і `code == STALE_REVIEW` | Відмова спричинена саме застарілою редакцією |
| `persisted(path, identifier) == before` | Не змінилися жодні поля рядка, revision, timestamps, snapshot/comment чи історія |
| GET залишається 200 і його JSON дорівнює `current_view` | Поточна редакція лишається доступною модератору без видимих змін |
| Актуальний Approve повертає 200 і точний результат Published | Відхиляється саме застаріла команда; допустиме схвалення не заблоковано |
| Published, незмінна revision, старий префікс history, +1 подія Pending Review → Published від Moderator | Успішне схвалення коректно змінює стан, зберігаючи попередню історію; Approve не створює новий цикл review |

### Додана цінність і межі

Наявний `test_send_queue_rejection_and_resubmission` перевіряє застарілий Reject. HUM-02 додає окремий stale Approve та позитивний контроль з актуальною редакцією. HUM-05 перевіряє календар і deadline, тому ці сценарії доповнюють один одного.

Пояснення підготовлено за опублікованим кодом і нормативними рядками; незалежний запуск HUM-02 у межах цього доповнення **не проводився**. Попередні 88 passed стосуються набору HUM-05 з інтегрованим HUM-01 і не є доказом запуску HUM-02. Тест не доводить повне покриття всіх races, RBAC або невідомих редакцій.

Статус письмового пояснення: **PERSONALLY CONFIRMED** 2026-12-13. Текст підготовлено за допомогою Codex і особисто прийнято Глібом за його прямим підтвердженням у чаті. Окремий усний захист не заявляється як проведений. Зміна лише документаційна; pytest повторно не запускався, Bandit/Ruff не запускались, production code і тести не змінено.


## Особисте приймання 2026-12-13

Гліб доручив зберегти його особисте підтвердження прийняття HUM-05 та розуміння HUM-02. Повний текст, джерело, прив'язки до SHA і підтвердження рев'ю M3 наведено в [записі особистого підтвердження](../../../reports/lr3/security/final/personal-confirmation.md). Ключові очікування підтверджено: Send після deadline успішний; stale Approve для старої відомої редакції повертає 409 STALE_REVIEW без змін, актуальний Approve переводить Internship у Published. Матеріали підготовлено з Codex та прийнято користувачем; це не запис про окремий усний виступ.
