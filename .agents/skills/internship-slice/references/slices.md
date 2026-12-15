# Карта підзрізів — internship-slice v2

Історичний статус ЛР2: локальний довідник, selection NOT RUN; instructor approval OPEN. Не альтернативна специфікація. Усі шляхи нижче від кореня репозиторію. Нормативні джерела: `docs/requirements.md` (§2 BR/GR, §3 FR, §4 US/AC, §6 data/state, §8 decisions), `docs/architecture.md` (§3–4.5 components, §5–6 DB/TX), `docs/api-contract.md` (§3 schemas, §4 operations by API-ID, §5 errors, §6 commands, §7 time/security, §8 recovery), `docs/traceability.csv` (future_test_id), `docs/lr2-implementation-plan.md` (§3–8). `audit/core-coverage-index.csv` з пакета LR2-INT-02 — перевірочний індекс, не нова специфікація і не обов’язковий runtime файл.

Відкривай лише секцію потрібного ID. ID зі списків — покажчики, не повний перелік усіх кейсів для конкретного patch: обери релевантні AC та CSV-рядки за FR/API/test ID; для кожного прочитай expected_result і db_effect у CSV. Cross FR не дозволяє реалізувати весь її обсяг. Груповий allowlist — лише верхня межа; один task = конкретна операція + мінімум тестів, зазвичай 3–5 точних файлів. Понад 5 — розділи або отримай явне погодження; shared schema/config/router/fixtures — окреме обґрунтування навіть якщо файл згадано. Не створюй порожні модулі. Усі критерії нижче — майбутні, NOT RUN; позитивний і негативний case, pytest/Ruff, safety review та людське приймання потрібні для завершення. За неповного контексту, конфлікту, непідтвердженого gate або виходу з allowlist — STOP. Макрогрупи не є одним implementation task.

## G2 foundation (окремий людський gate, не trigger для environment setup)

Читати `docs/lr2-implementation-plan.md` §2.1, §6 G2, `docs/architecture.md` §4, §5.2–5.4, §6; `docs/api-contract.md` §4 API-01; `docs/requirements.md` §5, §6.10–6.11. G2 лише після погодження викладача, selection/fallback і lab02-skill-v0. Python 3.14 за LR2-D-01 (3.14.5 локально перевірено на комп’ютері одного учасника), фактичні сумісні версії; людина встановлює залежності й проводить SQLite preflight (>=3.38, JSON, generated columns, FK, partial unique, safe WAL/DELETE fallback). Для SQLite 3.50.4 використовувати DELETE, доки виправлення WAL-reset bug не підтверджено. Підтвердити health, create_app з ізольованою tmp_path DB, ідемпотентну ініціалізацію дев’яти таблиць, без insecure seed або видалення даних; не реалізовувати продукт тут. Primary FR/AC: немає; G2 забезпечує технічні передумови наступних підзрізів, а не приймає продуктові FR. API-01; LR2-T01; HL-01, SQLITE-PREFLIGHT, ISO-01, FK-01, CORE-NO-LLM, SECRET-01. Пропонована верхня межа для майбутньої окремо погодженої foundation задачі: `app/main.py`, `app/config.py`, `app/data/db.py`, `app/data/uow.py`, `app/domain.py`, `app/security.py`, `app/clock.py`, `tests/conftest.py`, `tests/api/test_health.py`, `tests/repository/test_db_init.py`; lock/README/.gitignore людиною. Назви двох тестових файлів — пропозиція, затвердити точний список до редагування. STOP до тега або при невдалому preflight. Backup/restore та повне recovery не приписувати G2, вони закриваються M14.

## Макрогрупи

### SIM-S01 — Реєстрація, автентифікація та доступ

- Мета: Реєстрація, автентифікація та доступ.
- Primary FR: FR-01, FR-02, FR-03, FR-04. Cross/supporting: FR-05. Підзрізи: M01 M02.
- US: US-01, US-07, US-08, US-10. AC: AC-01.4, AC-07.11, AC-08.1, AC-10.1, AC-10.2, AC-10.3, AC-10.4, AC-10.5, LR1-AC-01, LR1-AC-02, LR1-AC-03, LR1-AC-04, LR1-AC-14.
- BR/GR: BR-01, BR-03, BR-04, BR-05, BR-06, BR-07, BR-08, GR-01, GR-02, GR-03, GR-04, GR-05, GR-06, GR-08. Relevant LR1-D: LR1-D-04, LR1-D-05, LR1-D-06, LR1-D-07, LR1-D-08, LR1-D-09, LR1-D-17, LR1-D-22, LR1-D-30, LR1-D-32, LR1-D-35, LR1-D-36, LR1-D-37, LR1-D-38, LR1-D-41, LR1-D-47, LR1-D-64, LR1-D-67, LR1-D-69, LR1-D-71, LR1-D-72, LR1-D-73, LR1-D-74, LR1-D-76, LR1-D-78, LR1-D-80, LR1-D-82, LR1-D-83, LR1-D-85, LR1-D-86.
- API: API-02, API-03, API-04; FR-04 CLI (no REST), API-02 public denial.
- Сутності: Company, Session, Student Profile, User Account.
- Залежності: G2 foundation.
- Межі файлів: app/api/auth.py; app/api/dependencies.py; app/api/errors.py; app/api/schemas.py; app/cli.py; app/clock.py; app/data/accounts.py; app/data/profiles.py; app/security.py; app/services/auth.py; tests/api/test_auth.py; tests/api/test_rbac.py; tests/repository/test_auth_tx.py; tests/unit/test_cli.py. Для окремого diff — тільки релевантна підмножина.
- Тематичні приймальні тести: LR2-T02, LR2-T03, LR2-T04, LR2-T05. Future IDs: AUTH-01, AUTH-02, CLI-01, CLI-02, CLI-PUBLIC-DENY, CLK-01, CT-06, DT-01, DT-02, DT-03, DT-04, DT-14, RBAC-ALL, SESSION-RETENTION, SG-02, TC-AC-10.1-API, TC-AC-10.2-API.
- Критерій завершення: Атомарний Signup, серверний RBAC і staff CLI; security/session invariant. Позитивні та негативні сценарії відповідних M перевірені, зміни прийнято людиною. Статус зараз NOT RUN.
- Джерела: план §3, відповідні підзрізи §4 нижче; requirements §2–4, §8 за переліченими ID, architecture §4.5 та конкретні секції дочірніх M, API §4 за наведеними ID, CSV за future_test_id.
- STOP: не прийнятий будь-який потрібний дочірній M, cross-integration або спільний gate; не реалізовувати всю групу одним diff.

### SIM-S02 — Профіль студента

- Мета: Профіль студента.
- Primary FR: FR-05. Cross/supporting: FR-03. Підзрізи: M03.
- US: US-01, US-05, US-07. AC: AC-01.1, AC-01.2, AC-01.3, AC-01.4, AC-01.5, AC-01.6, LR1-AC-05, LR1-AC-07, LR1-AC-09, LR1-AC-14.
- BR/GR: BR-01, BR-02, BR-03, BR-04, BR-05, BR-06, BR-07, BR-08, GR-01, GR-02, GR-03, GR-04, GR-05, GR-07, GR-08. Relevant LR1-D: LR1-D-07, LR1-D-17, LR1-D-18, LR1-D-22, LR1-D-30, LR1-D-31, LR1-D-32, LR1-D-33, LR1-D-46, LR1-D-47, LR1-D-51, LR1-D-56, LR1-D-76, LR1-D-79, LR1-D-80, LR1-D-86.
- API: API-05, API-06.
- Сутності: Session, Student Profile, User Account.
- Залежності: SIM-S01.
- Межі файлів: app/api/profile.py; app/api/schemas.py; app/data/profiles.py; app/services/profile.py; tests/api/test_profile.py; tests/unit/test_validation.py. Для окремого diff — тільки релевантна підмножина.
- Тематичні приймальні тести: LR2-T06. Future IDs: DT-05, DT-06, DT-07, LWW-01, PT-01, PT-02, PT-05, PT-08, PT-12, PT-13, TC-AC-01.1-API, TC-AC-01.2-API, TC-AC-01.3-API, TC-AC-01.4-API, TC-AC-01.5-API.
- Критерій завершення: Читання/часткове редагування лише own Profile; resultant validation. Позитивні та негативні сценарії відповідних M перевірені, зміни прийнято людиною. Статус зараз NOT RUN.
- Джерела: план §3, відповідні підзрізи §4 нижче; requirements §2–4, §8 за переліченими ID, architecture §4.5 та конкретні секції дочірніх M, API §4 за наведеними ID, CSV за future_test_id.
- STOP: не прийнятий будь-який потрібний дочірній M, cross-integration або спільний gate; не реалізовувати всю групу одним diff.

### SIM-S03 — Практики, модерація та Closed

- Мета: Практики, модерація та Closed.
- Primary FR: FR-16, FR-18, FR-17, FR-19, FR-20. Cross/supporting: FR-03, FR-27. Підзрізи: M04 M05.
- US: US-04, US-05, US-07, US-08. AC: AC-04.4, AC-05.1, AC-05.5, AC-05.6, AC-07.1, AC-07.10, AC-07.11, AC-07.12, AC-07.13, AC-07.14, AC-07.15, AC-07.2, AC-07.3, AC-07.4, AC-07.5, AC-07.6, AC-07.7, AC-07.8, AC-07.9, AC-08.5, LR1-AC-07, LR1-AC-08, LR1-AC-09, LR1-AC-14.
- BR/GR: BR-01, BR-02, BR-03, BR-04, BR-05, BR-06, BR-07, BR-08, GR-01, GR-02, GR-03, GR-04, GR-05, GR-06, GR-07, GR-08. Relevant LR1-D: LR1-D-04, LR1-D-05, LR1-D-06, LR1-D-10, LR1-D-12, LR1-D-13, LR1-D-17, LR1-D-20, LR1-D-21, LR1-D-22, LR1-D-30, LR1-D-39, LR1-D-43, LR1-D-44, LR1-D-49, LR1-D-50, LR1-D-53, LR1-D-54, LR1-D-56, LR1-D-57, LR1-D-59, LR1-D-61, LR1-D-65, LR1-D-66, LR1-D-69, LR1-D-70, LR1-D-72, LR1-D-74, LR1-D-77, LR1-D-79, LR1-D-80, LR1-D-81, LR1-D-86, LR1-D-87.
- API: API-14, API-15, API-16, API-17, API-18, API-19, API-20, API-21.
- Сутності: Company, Internship, Internship Status History, Session, User Account.
- Залежності: SIM-S01.
- Межі файлів: app/api/internships.py; app/api/schemas.py; app/data/history.py; app/data/internships.py; app/services/internships.py; tests/api/test_internships.py; tests/api/test_moderation.py; tests/concurrency/test_internship_races.py; tests/repository/test_internship_tx.py; tests/unit/test_internship_states.py. Для окремого diff — тільки релевантна підмножина.
- Тематичні приймальні тести: LR2-T10, LR2-T11, LR2-T12, LR2-T13. Future IDs: AT-01, CLOSED-08, CT-04, DT-08, DT-13, LWW-03, MAT-INT-12, MAT-INT-23, MAT-INT-24, MAT-INT-35, MAT-INT-42, MAT-INT-51, MOD-03, MOD-04, PT-07, PT-12, PT-14, TC-AC-07.1-API, TC-AC-07.10-API, TC-AC-07.12-API, TC-AC-07.13-API, TC-AC-07.2-API, TC-AC-07.3-API, TC-AC-07.8-API.
- Критерій завершення: 5 переходів Internship, own management, snapshot/revision; Closed cross-guard після S05/S06. Позитивні та негативні сценарії відповідних M перевірені, зміни прийнято людиною. Статус зараз NOT RUN.
- Джерела: план §3, відповідні підзрізи §4 нижче; requirements §2–4, §8 за переліченими ID, architecture §4.5 та конкретні секції дочірніх M, API §4 за наведеними ID, CSV за future_test_id.
- STOP: не прийнятий будь-який потрібний дочірній M, cross-integration або спільний gate; не реалізовувати всю групу одним diff.

### SIM-S04 — Каталог, пошук і деталі

- Мета: Каталог, пошук і деталі.
- Primary FR: FR-06, FR-08, FR-07. Cross/supporting: FR-09, FR-20. Підзрізи: M06 M07.
- US: US-02, US-03, US-04, US-05. AC: AC-02.1, AC-02.2, AC-02.3, AC-02.4, AC-02.5, AC-02.6, AC-02.7, AC-03.1, AC-03.2, AC-03.3, AC-03.4, AC-03.5, AC-03.6, AC-04.1, AC-04.2, AC-04.3, AC-04.4, AC-04.5, AC-05.6, LR1-AC-06.
- BR/GR: BR-01, BR-03, BR-04, BR-05, BR-06, BR-07, BR-08, GR-02, GR-03, GR-04, GR-05, GR-06, GR-08. Relevant LR1-D: LR1-D-01, LR1-D-10, LR1-D-18, LR1-D-19, LR1-D-33, LR1-D-46, LR1-D-47, LR1-D-48, LR1-D-53, LR1-D-57, LR1-D-65, LR1-D-76, LR1-D-84, LR1-D-86, LR1-D-88.
- API: API-07, API-08.
- Сутності: Application, Company, Company (read projections), Internship, Session, Student Profile, User Account.
- Залежності: SIM-S01, SIM-S03; persisted Application fixtures.
- Межі файлів: app/api/internships.py; app/api/schemas.py; app/data/applications.py; app/data/internships.py; app/domain.py; app/services/internships.py; tests/api/test_catalogue.py; tests/unit/test_apply_guards.py; tests/unit/test_catalogue_predicates.py. Для окремого diff — тільки релевантна підмножина.
- Тематичні приймальні тести: LR2-T07, LR2-T08, LR2-T09. Future IDs: CLOSED-01, CLOSED-02, DT-10, DT-16, TC-AC-02.1-API, TC-AC-02.3-API, TC-AC-02.4-API, TC-AC-02.6-API, TC-AC-02.7-API, TC-AC-03.1-API, TC-AC-03.2-API, TC-AC-03.3-API, TC-AC-03.4-API, TC-AC-03.5-API, TC-AC-03.6-API, TC-AC-04.1-API, TC-AC-04.2-API, TC-AC-04.3-API, TC-AC-04.4-API, TC-AC-04.5-API.
- Критерій завершення: Published-only, точні read models, фільтри AND, експеримент перед M07 integration. Позитивні та негативні сценарії відповідних M перевірені, зміни прийнято людиною. Статус зараз NOT RUN.
- Джерела: план §3, відповідні підзрізи §4 нижче; requirements §2–4, §8 за переліченими ID, architecture §4.5 та конкретні секції дочірніх M, API §4 за наведеними ID, CSV за future_test_id.
- STOP: не прийнятий будь-який потрібний дочірній M, cross-integration або спільний gate; не реалізовувати всю групу одним diff.

### SIM-S05 — Заявки студента та історія

- Мета: Заявки студента та історія.
- Primary FR: FR-09, FR-10, FR-11, FR-12, FR-14, FR-13, FR-15, FR-27. Cross/supporting: FR-16, FR-17, FR-19, FR-20, FR-22, FR-23. Підзрізи: M08 M09 M10.
- US: US-04, US-05, US-06, US-07, US-08. AC: AC-04.2, AC-04.3, AC-04.4, AC-05.1, AC-05.2, AC-05.3, AC-05.4, AC-05.5, AC-05.6, AC-05.7, AC-05.8, AC-06.1, AC-06.2, AC-06.3, AC-06.4, AC-06.5, AC-06.6, AC-06.7, AC-06.8, AC-06.9, AC-07.1, AC-07.4, AC-07.5, AC-07.9, AC-08.2, AC-08.3, LR1-AC-07, LR1-AC-09, LR1-AC-12, LR1-AC-13.
- BR/GR: BR-02, BR-03, BR-04, BR-05, BR-06, BR-07, BR-08, GR-02, GR-03, GR-04, GR-05, GR-06, GR-07, GR-08. Relevant LR1-D: LR1-D-12, LR1-D-14, LR1-D-22, LR1-D-34, LR1-D-39, LR1-D-40, LR1-D-43, LR1-D-47, LR1-D-48, LR1-D-55, LR1-D-56, LR1-D-57, LR1-D-58, LR1-D-62, LR1-D-65, LR1-D-66, LR1-D-67, LR1-D-68, LR1-D-69, LR1-D-70, LR1-D-72, LR1-D-73, LR1-D-74, LR1-D-80, LR1-D-82, LR1-D-84, LR1-D-85, LR1-D-86, LR1-D-87, LR1-D-88.
- API: API-09, API-10, API-11, API-12, API-13, API-24.
- Сутності: Accepted Notification, Application, Application Status History, Company, Internship, Internship Status History, Session, Student Profile.
- Залежності: SIM-S01, SIM-S03, SIM-S04; S02 не є prerequisite для Apply.
- Межі файлів: app/api/applications.py; app/api/notifications.py; app/api/schemas.py; app/data/applications.py; app/data/history.py; app/data/notifications.py; app/domain.py; app/services/applications.py; app/services/notifications.py; tests/api/test_application_status.py; tests/api/test_applications.py; tests/api/test_own_applications.py; tests/concurrency/test_application_races.py; tests/repository/test_application_tx.py; tests/repository/test_history.py; tests/unit/test_application_states.py. Для окремого diff — тільки релевантна підмножина.
- Тематичні приймальні тести: LR2-T09, LR2-T14, LR2-T15, LR2-T16, LR2-T17, LR2-T18. Future IDs: AT-01, AT-02, AT-03, AT-04, AT-05, AUDIT-01, CLK-02, CLOSED-03, CLOSED-04, CLOSED-05, CLOSED-06, CT-01, CT-02, CT-05, DT-10, DT-11, FK-01, MAT-APP-11, MAT-APP-12, MAT-APP-27, MAT-APP-37, MAT-APP-47, PT-12, REC-SU, TC-AC-04.2-API, TC-AC-04.3-API, TC-AC-05.1-API, TC-AC-05.2-API, TC-AC-05.3-API, TC-AC-05.4-API, TC-AC-05.5-API, TC-AC-05.6-API, TC-AC-06.1-API, TC-AC-06.2-API, TC-AC-06.3-API, TC-AC-06.4-API, TC-AC-06.5-API, TC-AC-06.6-API, TC-AC-06.7-API, TC-AC-06.8-API, TC-AC-06.9-API.
- Критерій завершення: Create/duplicate, A01–04, own history; спільний FR-27; Dashboard final S06. Позитивні та негативні сценарії відповідних M перевірені, зміни прийнято людиною. Статус зараз NOT RUN.
- Джерела: план §3, відповідні підзрізи §4 нижче; requirements §2–4, §8 за переліченими ID, architecture §4.5 та конкретні секції дочірніх M, API §4 за наведеними ID, CSV за future_test_id.
- STOP: не прийнятий будь-який потрібний дочірній M, cross-integration або спільний gate; не реалізовувати всю групу одним diff.

### SIM-S06 — Кандидати, відбір, Accepted Notification

- Мета: Кандидати, відбір, Accepted Notification.
- Primary FR: FR-21, FR-22, FR-23. Cross/supporting: FR-05, FR-13, FR-15, FR-18, FR-20, FR-27. Підзрізи: M11 M12 M13.
- US: US-01, US-06, US-08. AC: AC-01.4, AC-06.3, AC-06.8, AC-08.1, AC-08.2, AC-08.3, AC-08.4, AC-08.5, AC-08.6, AC-08.7, AC-08.8, LR1-AC-10, LR1-AC-11, LR1-AC-12, LR1-AC-13.
- BR/GR: BR-01, BR-03, BR-04, BR-05, BR-06, BR-07, BR-08, GR-02, GR-03, GR-04, GR-05, GR-06, GR-07, GR-08. Relevant LR1-D: LR1-D-10, LR1-D-11, LR1-D-12, LR1-D-15, LR1-D-16, LR1-D-22, LR1-D-33, LR1-D-40, LR1-D-43, LR1-D-47, LR1-D-52, LR1-D-55, LR1-D-58, LR1-D-62, LR1-D-65, LR1-D-66, LR1-D-70, LR1-D-72, LR1-D-73, LR1-D-74, LR1-D-76, LR1-D-80, LR1-D-84, LR1-D-85, LR1-D-86, LR1-D-87, LR1-D-88.
- API: API-22, API-23, API-24, API-25.
- Сутності: Accepted Notification, Application, Application Status History, Company, Internship, Student Profile.
- Залежності: SIM-S01–05 (потрібні конкретні готові підзрізи).
- Межі файлів: app/api/applications.py; app/api/notifications.py; app/api/schemas.py; app/data/applications.py; app/data/history.py; app/data/notifications.py; app/services/applications.py; app/services/notifications.py; tests/api/test_candidate_status.py; tests/api/test_candidates.py; tests/api/test_notifications.py; tests/concurrency/test_application_races.py; tests/repository/test_application_tx.py; tests/repository/test_notification_persistence.py. Для окремого diff — тільки релевантна підмножина.
- Тематичні приймальні тести: LR2-T19, LR2-T20. Future IDs: AT-05, CLOSED-07, CT-03, DT-12, MAT-APP-23, MAT-APP-34, MAT-APP-36, MAT-APP-45, MAT-APP-46, NT-01, NT-02, NT-03, NT-04, NT-05, NT-06, NT-07, PLACES-01, PRIV-01, PRIV-02, REC-MR, STALE-01, TC-AC-08.1-API, TC-AC-08.2-API, TC-AC-08.3-API, TC-AC-08.4-API, TC-AC-08.5-API, TC-AC-08.6, TC-AC-08.6-API, TC-AC-08.8-API.
- Критерій завершення: Seven-field privacy, A05–09, Accept atomic notification, mark-read/dashboard final. Позитивні та негативні сценарії відповідних M перевірені, зміни прийнято людиною. Статус зараз NOT RUN.
- Джерела: план §3, відповідні підзрізи §4 нижче; requirements §2–4, §8 за переліченими ID, architecture §4.5 та конкретні секції дочірніх M, API §4 за наведеними ID, CSV за future_test_id.
- STOP: не прийнятий будь-який потрібний дочірній M, cross-integration або спільний gate; не реалізовувати всю групу одним diff.

## Підзрізи

### M01 — Student/Company Signup

- Мета: Student/Company Signup.
**Група:** SIM-S01. **FR primary:** FR-01. **Cross/support:** FR-02, FR-04, FR-05.
- US: US-01, US-10.
- AC: AC-01.4, AC-10.1, AC-10.2, AC-10.4, LR1-AC-01, LR1-AC-02, LR1-AC-04.
- BR/GR: BR-01, BR-04, GR-01, GR-03, GR-04, GR-05.
- Технічні рішення LR1: LR1-D-04, LR1-D-05, LR1-D-06, LR1-D-07, LR1-D-17, LR1-D-30, LR1-D-32, LR1-D-38, LR1-D-41, LR1-D-47, LR1-D-64, LR1-D-67, LR1-D-69, LR1-D-72, LR1-D-73, LR1-D-74, LR1-D-76, LR1-D-80, LR1-D-85, LR1-D-86.
- API: API-02.
- Сутності: User Account, Student Profile, Company, Session.
- Залежності: G2 DB/UoW, security, clock; no dependency on Profile endpoint.
- Дозволені модулі/тести (гранична множина): `app/api/auth.py`, `app/api/schemas.py`, `app/services/auth.py`, `app/data/accounts.py`, `app/data/profiles.py`, `app/security.py`, `tests/api/test_auth.py`, `tests/repository/test_auth_tx.py`. Спільні файли — тільки після окремого погодження.
- Мінімальні тематичні перевірки: LR2-T02, LR2-T03. Existing future_test_id: TC-AC-10.1-API, TC-AC-10.2-API, DT-01, DT-02, DT-03, DT-04, SG-02, CT-06, CLI-PUBLIC-DENY.
- Критерій завершення: Atomic account + role entity + session; staff rejected; no raw credential; duplicate normalized login safe; transaction proof.
- Читати: requirements §2–4 за наведеними FR/AC/BR/GR, §6.1, 6.3, 6.6, 6.8, 6.10, §8 за D-ID; architecture §4.5, §5.2, 6.1, 6.4, 7.1–7.2; API §3 потрібні schemas, §4 тільки названі operations, §5/6/7/8 за застосовністю; traceability за test ID; план §4 M01, §5.2, §6.
- STOP: G2 не прийнято, немає атомарної TX/role schema або signup змішує staff provisioning.

### M02 — Login, Logout, RBAC, CLI

- Мета: Login, Logout, RBAC, CLI.
**Група:** SIM-S01. **FR primary:** FR-02, FR-03, FR-04. **Cross/support:** FR-01.
- US: US-07, US-08, US-10.
- AC: AC-07.11, AC-08.1, AC-10.2, AC-10.3, AC-10.4, AC-10.5, LR1-AC-02, LR1-AC-03, LR1-AC-04, LR1-AC-14.
- BR/GR: BR-01, BR-03, BR-04, BR-05, BR-06, BR-07, BR-08, GR-01, GR-02, GR-03, GR-04, GR-05, GR-06, GR-08.
- Технічні рішення LR1: LR1-D-08, LR1-D-09, LR1-D-17, LR1-D-22, LR1-D-32, LR1-D-35, LR1-D-36, LR1-D-37, LR1-D-38, LR1-D-64, LR1-D-71, LR1-D-73, LR1-D-74, LR1-D-76, LR1-D-78, LR1-D-80, LR1-D-82, LR1-D-83, LR1-D-85, LR1-D-86.
- API: API-03, API-04; CLI.
- Сутності: User Account, Session, Student Profile, Company.
- Залежності: M01; runtime/clock/UoW.
- Дозволені модулі/тести (гранична множина): `app/api/auth.py`, `app/api/dependencies.py`, `app/api/errors.py`, `app/services/auth.py`, `app/data/accounts.py`, `app/security.py`, `app/clock.py`, `app/cli.py`, `tests/api/test_auth.py`, `tests/api/test_rbac.py`, `tests/unit/test_cli.py`. Спільні файли — тільки після окремого погодження.
- Мінімальні тематичні перевірки: LR2-T04, LR2-T05. Existing future_test_id: AUTH-01, AUTH-02, RBAC-ALL, CLI-01, CLI-02, CLI-PUBLIC-DENY, CLK-01, SESSION-RETENTION, DT-14.
- Критерій завершення: Trusted sessions and role; protected dependencies and service checks; CLI bootstrap/staff only; no public admin endpoint. Later repeat RBAC over all installed routes.
- Читати: requirements §2–4 за наведеними FR/AC/BR/GR, §6.1, 6.6, 6.8, 6.10–6.11, §8 за D-ID; architecture §4.5, §6.1–6.2, 6.4; API §3 потрібні schemas, §4 тільки названі operations, §5/6/7/8 за застосовністю; traceability за test ID; план §4 M02, §5.2, §6.
- STOP: M01 не прийнято або security/session/clock не визначено.

### M03 — Own Profile GET/PATCH

- Мета: Own Profile GET/PATCH.
**Група:** SIM-S02. **FR primary:** FR-05. **Cross/support:** FR-03.
- US: US-01, US-05, US-07.
- AC: AC-01.1, AC-01.2, AC-01.3, AC-01.4, AC-01.5, AC-01.6, LR1-AC-05, LR1-AC-07, LR1-AC-09, LR1-AC-14.
- BR/GR: BR-01, BR-02, BR-03, BR-04, BR-05, BR-06, BR-07, BR-08, GR-01, GR-02, GR-03, GR-04, GR-05, GR-07, GR-08.
- Технічні рішення LR1: LR1-D-07, LR1-D-17, LR1-D-18, LR1-D-22, LR1-D-30, LR1-D-31, LR1-D-32, LR1-D-33, LR1-D-46, LR1-D-47, LR1-D-51, LR1-D-56, LR1-D-76, LR1-D-79, LR1-D-80, LR1-D-86.
- API: API-05, API-06.
- Сутності: Student Profile, User Account, Session.
- Залежності: M01, M02.
- Дозволені модулі/тести (гранична множина): `app/api/profile.py`, `app/api/schemas.py`, `app/services/profile.py`, `app/data/profiles.py`, `tests/api/test_profile.py`, `tests/unit/test_validation.py`. Спільні файли — тільки після окремого погодження.
- Мінімальні тематичні перевірки: LR2-T06. Existing future_test_id: TC-AC-01.1-API, TC-AC-01.2-API, TC-AC-01.3-API, TC-AC-01.4-API, TC-AC-01.5-API, DT-05, DT-06, DT-07, PT-01, PT-02, PT-05, PT-08, PT-12, PT-13, LWW-01.
- Критерій завершення: Own six-field projection, initial nulls, merge and resultant required fields; null/[]/omission/no-op/invalid rollback; role isolation.
- Читати: requirements §2–4 за наведеними FR/AC/BR/GR, §6.1, 6.4, 6.6, 6.11, §8 за D-ID; architecture §4.5, §5.2, 6.3–6.4; API §3 потрібні schemas, §4 тільки названі operations, §5/6/7/8 за застосовністю; traceability за test ID; план §4 M03, §5.2, §6.
- STOP: Немає прийнятого M02, невизначене правило PATCH або потрібна зміна іншої ролі.

### M04 — Company Internship create/read/PATCH

- Мета: Company Internship create/read/PATCH.
**Група:** SIM-S03. **FR primary:** FR-16, FR-18. **Cross/support:** FR-17, FR-27, FR-03.
- US: US-05, US-07.
- AC: AC-05.1, AC-07.1, AC-07.10, AC-07.13, AC-07.15, AC-07.2, AC-07.7, LR1-AC-07, LR1-AC-09, LR1-AC-14.
- BR/GR: BR-01, BR-02, BR-03, BR-04, BR-05, BR-06, BR-07, BR-08, GR-01, GR-02, GR-03, GR-04, GR-05, GR-06, GR-07, GR-08.
- Технічні рішення LR1: LR1-D-04, LR1-D-05, LR1-D-06, LR1-D-10, LR1-D-17, LR1-D-20, LR1-D-21, LR1-D-22, LR1-D-30, LR1-D-44, LR1-D-49, LR1-D-50, LR1-D-53, LR1-D-56, LR1-D-69, LR1-D-70, LR1-D-72, LR1-D-77, LR1-D-79, LR1-D-80, LR1-D-86.
- API: API-14, API-15, API-16, API-17.
- Сутності: Company, Internship, Internship Status History, User Account, Session.
- Залежності: M01, M02; initial Internship history repo from DB foundation.
- Дозволені модулі/тести (гранична множина): `app/api/internships.py`, `app/api/schemas.py`, `app/services/internships.py`, `app/data/internships.py`, `app/data/history.py`, `tests/api/test_internships.py`, `tests/repository/test_internship_tx.py`. Спільні файли — тільки після окремого погодження.
- Мінімальні тематичні перевірки: LR2-T10. Existing future_test_id: TC-AC-07.1-API, TC-AC-07.2-API, TC-AC-07.10-API, TC-AC-07.13-API, DT-08, PT-07, PT-12, LWW-03, AT-01.
- Критерій завершення: Owned draft create with one initial event; 12 allowed fields and partial validation; no status through PATCH; own only, no-op/invalid unchanged; management representation.
- Читати: requirements §2–4 за наведеними FR/AC/BR/GR, §6.1, 6.3–6.4, 6.6–6.7, §8 за D-ID; architecture §4.5, §5.2–5.4, 6.4; API §3 потрібні schemas, §4 тільки названі operations, §5/6/7/8 за застосовністю; traceability за test ID; план §4 M04, §5.2, §6.
- STOP: Немає own guard чи history primitive; status command виходить за межі M04.

### M05 — Send, Moderator approve/reject, Close

- Мета: Send, Moderator approve/reject, Close.
**Група:** SIM-S03. **FR primary:** FR-17, FR-19, FR-20. **Cross/support:** FR-18, FR-27.
- US: US-04, US-05, US-07, US-08.
- AC: AC-04.4, AC-05.5, AC-05.6, AC-07.11, AC-07.12, AC-07.13, AC-07.14, AC-07.3, AC-07.4, AC-07.5, AC-07.6, AC-07.7, AC-07.8, AC-07.9, AC-08.5, LR1-AC-08, LR1-AC-09.
- BR/GR: BR-01, BR-05, BR-06, BR-07, BR-08, GR-03, GR-04, GR-05, GR-06, GR-08.
- Технічні рішення LR1: LR1-D-10, LR1-D-12, LR1-D-13, LR1-D-20, LR1-D-22, LR1-D-39, LR1-D-43, LR1-D-44, LR1-D-49, LR1-D-54, LR1-D-57, LR1-D-59, LR1-D-61, LR1-D-65, LR1-D-66, LR1-D-70, LR1-D-72, LR1-D-74, LR1-D-77, LR1-D-79, LR1-D-80, LR1-D-81, LR1-D-87.
- API: API-18, API-19, API-20, API-21.
- Сутності: Company, Internship, Internship Status History, User Account, Session.
- Залежності: M04; M06/M08/M09/M12 later prove cross-workflow Closed guards; not a prerequisite cycle.
- Дозволені модулі/тести (гранична множина): `app/api/internships.py`, `app/api/schemas.py`, `app/services/internships.py`, `app/data/internships.py`, `app/data/history.py`, `tests/api/test_moderation.py`, `tests/unit/test_internship_states.py`, `tests/concurrency/test_internship_races.py`. Спільні файли — тільки після окремого погодження.
- Мінімальні тематичні перевірки: LR2-T11, LR2-T12, LR2-T13. Existing future_test_id: TC-AC-07.3-API, TC-AC-07.8-API, TC-AC-07.12-API, MAT-INT-12, MAT-INT-42, MAT-INT-23, MAT-INT-24, MAT-INT-35, MAT-INT-51, PT-14, DT-13, CT-04, MOD-03, MOD-04, CLOSED-08.
- Критерій завершення: All 5 Internship transitions, snapshot/revision/comment, stale known vs unknown cycle, owner/Moderator guards; no candidate data; cross-guards remain integration gate M14.
- Читати: requirements §2–4 за наведеними FR/AC/BR/GR, §6.1–6.3, 6.6–6.9, 6.11, §8 за D-ID; architecture §4.5, §5.2–5.4, 6.4, 7.4; API §3 потрібні schemas, §4 тільки названі operations, §5/6/7/8 за застосовністю; traceability за test ID; план §4 M05, §5.2, §6.
- STOP: M04 не прийнято, непогоджена зміна state/revision або залежність на повний M08/M09 створює цикл.

### M06 — Published Catalogue та Internship details

- Мета: Published Catalogue та Internship details.
**Група:** SIM-S04. **FR primary:** FR-06, FR-08. **Cross/support:** FR-09, FR-20.
- US: US-02, US-04, US-05.
- AC: AC-02.1, AC-02.2, AC-02.3, AC-02.4, AC-02.5, AC-02.6, AC-02.7, AC-04.1, AC-04.2, AC-04.3, AC-04.4, AC-04.5, AC-05.6.
- BR/GR: BR-01, BR-03, BR-04, BR-05, BR-06, BR-07, BR-08, GR-02, GR-03, GR-04, GR-05, GR-06, GR-08.
- Технічні рішення LR1: LR1-D-01, LR1-D-10, LR1-D-19, LR1-D-47, LR1-D-48, LR1-D-53, LR1-D-57, LR1-D-65, LR1-D-84, LR1-D-86, LR1-D-88.
- API: API-07, API-08.
- Сутності: Internship, Company, Application, Student Profile, User Account, Session.
- Залежності: M02, M04, M05; Application table/read guard from G2 schema, tested with synthetic persisted fixtures; M08 reuses eligibility helper rather than circular service call.
- Дозволені модулі/тести (гранична множина): `app/api/internships.py`, `app/api/schemas.py`, `app/services/internships.py`, `app/data/internships.py`, `app/data/applications.py`, `app/domain.py`, `tests/api/test_catalogue.py`, `tests/unit/test_apply_guards.py`. Спільні файли — тільки після окремого погодження.
- Мінімальні тематичні перевірки: LR2-T07, LR2-T09. Existing future_test_id: TC-AC-02.1-API, TC-AC-02.3-API, TC-AC-02.4-API, TC-AC-02.6-API, TC-AC-02.7-API, TC-AC-04.1-API, TC-AC-04.2-API, TC-AC-04.3-API, TC-AC-04.4-API, TC-AC-04.5-API, CLOSED-01, CLOSED-02, DT-10.
- Критерій завершення: Published catalogue incl expired; direct Closed detail; Student guard fields with exact enum, C/M absent; no hidden rows. API-07 final filter acceptance M07. API-08 full behavior validated against persisted Application fixtures; no fake can_apply.
- Читати: requirements §2–4 за наведеними FR/AC/BR/GR, §6.1–6.2, 6.6, 6.8, 6.11, §8 за D-ID; architecture §4.5, §4.5, 5.2–5.4, 6.2; API §3 потрібні schemas, §4 тільки названі operations, §5/6/7/8 за застосовністю; traceability за test ID; план §4 M06, §5.2, §6.
- STOP: Немає persisted fixtures/eligibility; не підміняти API-08 dummy response.

### M07 — Catalogue search / exact AND filters + experiment

- Мета: Catalogue search / exact AND filters + experiment.
**Група:** SIM-S04. **FR primary:** FR-07. **Cross/support:** FR-06.
- US: US-03.
- AC: AC-03.1, AC-03.2, AC-03.3, AC-03.4, AC-03.5, AC-03.6, LR1-AC-06.
- BR/GR: GR-02, GR-03, GR-05, GR-06.
- Технічні рішення LR1: LR1-D-18, LR1-D-19, LR1-D-33, LR1-D-46, LR1-D-53, LR1-D-57, LR1-D-76, LR1-D-86, LR1-D-88.
- API: API-07.
- Сутності: Internship, Company (read projections), User Account, Session.
- Залежності: M06; before either experimental predicate is implemented/integrated, freeze common contract and fixtures.
- Дозволені модулі/тести (гранична множина): `app/api/internships.py`, `app/api/schemas.py`, `app/services/internships.py`, `app/data/internships.py`, `app/domain.py`, `tests/unit/test_catalogue_predicates.py`, `tests/api/test_catalogue.py`. Спільні файли — тільки після окремого погодження.
- Мінімальні тематичні перевірки: LR2-T08. Existing future_test_id: TC-AC-03.1-API, TC-AC-03.2-API, TC-AC-03.3-API, TC-AC-03.4-API, TC-AC-03.5-API, TC-AC-03.6-API, DT-16.
- Критерій завершення: Experiment first; both exact predicates integrated only afterward; all q and filters AND; normalized direction/technology, exact format/company_id; C/M query denial, [] and stable order.
- Читати: requirements §2–4 за наведеними FR/AC/BR/GR, §6.1, 6.6, 6.8, 6.11, §8 за D-ID; architecture §4.5, §4.5, 5.4; API §3 потрібні schemas, §4 тільки названі operations, §5/6/7/8 за застосовністю; traceability за test ID; план §4 M07, §5.2, §6.
- STOP: Експеримент не розпочато/не завершено відповідно до спеціального gate; не генерувати no-AI код.

### M08 — Create Application, Apply guards, duplicate/reapply

- Мета: Create Application, Apply guards, duplicate/reapply.
**Група:** SIM-S05. **FR primary:** FR-09, FR-10, FR-11. **Cross/support:** FR-20, FR-27.
- US: US-04, US-05, US-06, US-07.
- AC: AC-04.2, AC-04.3, AC-04.4, AC-05.1, AC-05.2, AC-05.3, AC-05.4, AC-05.6, AC-05.7, AC-05.8, AC-07.1, AC-07.9, LR1-AC-07, LR1-AC-13.
- BR/GR: BR-02, BR-03, BR-04, BR-05, BR-06, BR-07, BR-08, GR-02, GR-03, GR-04, GR-05, GR-07, GR-08.
- Технічні рішення LR1: LR1-D-12, LR1-D-14, LR1-D-22, LR1-D-34, LR1-D-39, LR1-D-43, LR1-D-47, LR1-D-48, LR1-D-55, LR1-D-57, LR1-D-58, LR1-D-65, LR1-D-67, LR1-D-68, LR1-D-69, LR1-D-70, LR1-D-72, LR1-D-73, LR1-D-74, LR1-D-80, LR1-D-86.
- API: API-09.
- Сутності: Student Profile, Internship, Application, Application Status History, Company, Session.
- Залежності: M02, M04–M06; reuse common eligibility/pair guard; no Profile completeness dependency; M07 order optional except final end-to-end.
- Дозволені модулі/тести (гранична множина): `app/api/applications.py`, `app/api/schemas.py`, `app/services/applications.py`, `app/data/applications.py`, `app/data/history.py`, `app/domain.py`, `tests/api/test_applications.py`, `tests/repository/test_application_tx.py`, `tests/concurrency/test_application_races.py`. Спільні файли — тільки після окремого погодження.
- Мінімальні тематичні перевірки: LR2-T09, LR2-T14, LR2-T15. Existing future_test_id: TC-AC-04.2-API, TC-AC-04.3-API, TC-AC-05.1-API, TC-AC-05.2-API, TC-AC-05.3-API, TC-AC-05.4-API, DT-10, DT-11, CT-01, FK-01, AT-01, CLOSED-03.
- Критерій завершення: New Draft or direct Submitted, initial history, correct reference and submission time, active/Accepted unique pair including race; reapply creates new ID; no profile completeness blocker. Precondition for M09: common UoW/history repo and command schema frozen, no A01 implementation.
- Читати: requirements §2–4 за наведеними FR/AC/BR/GR, §6.1–6.3, 6.6–6.8, 6.11, §8 за D-ID; architecture §4.5, §5.2–5.4, 6.2–6.4, 7.3; API §3 потрібні schemas, §4 тільки названі operations, §5/6/7/8 за застосовністю; traceability за test ID; план §4 M08, §5.2, §6.
- STOP: Немає common eligibility/UoW/history або пропонується реалізація A01 наперед.

### M09 — Resume/Save/Submit/Withdraw; controlled AI-draft A01

- Мета: Resume/Save/Submit/Withdraw; controlled AI-draft A01.
**Група:** SIM-S05. **FR primary:** FR-12, FR-14. **Cross/support:** FR-09, FR-11, FR-20, FR-27.
- US: US-04, US-05, US-06, US-07, US-08.
- AC: AC-04.2, AC-05.5, AC-05.6, AC-05.7, AC-05.8, AC-06.2, AC-06.3, AC-06.4, AC-06.5, AC-06.8, AC-07.9, AC-08.3, LR1-AC-07, LR1-AC-09, LR1-AC-12, LR1-AC-13.
- BR/GR: BR-02, BR-03, BR-04, BR-05, BR-06, BR-07, BR-08, GR-02, GR-03, GR-04, GR-05, GR-07, GR-08.
- Технічні рішення LR1: LR1-D-12, LR1-D-14, LR1-D-22, LR1-D-39, LR1-D-43, LR1-D-48, LR1-D-55, LR1-D-56, LR1-D-57, LR1-D-58, LR1-D-62, LR1-D-65, LR1-D-68, LR1-D-69, LR1-D-70, LR1-D-72, LR1-D-74, LR1-D-80, LR1-D-82, LR1-D-86, LR1-D-87.
- API: API-11, API-12, API-13.
- Сутності: Application, Application Status History, Internship, Student Profile, Session.
- Залежності: M08, M02; common schema, UoW/clock/guard, create/history tests green. M10 finalizes complete API-11 read model. No dependency on M12 acceptance..
- Дозволені модулі/тести (гранична множина): `app/api/applications.py`, `app/api/schemas.py`, `app/services/applications.py`, `app/data/applications.py`, `app/data/history.py`, `tests/api/test_application_status.py`, `tests/repository/test_application_tx.py`, `tests/unit/test_application_states.py`, `tests/concurrency/test_application_races.py`. Спільні файли — тільки після окремого погодження.
- Мінімальні тематичні перевірки: LR2-T16, LR2-T17. Existing future_test_id: TC-AC-05.5-API, TC-AC-05.6-API, TC-AC-06.2-API, TC-AC-06.3-API, TC-AC-06.4-API, MAT-APP-12, MAT-APP-27, MAT-APP-37, MAT-APP-47, MAT-APP-11, CT-02, CT-05, DT-10, PT-12, AT-03, AT-05, CLOSED-04, CLOSED-05, CLOSED-06, REC-SU.
- Критерій завершення: A01 implemented in first bounded Codex patch then saved/reviewed; Skill v1 commit before subsequent tasks. Remaining resume/save no-op and A02–04; no terminal reopen/delete, scoped guard and history atomic. API-11 complete only after M10.
- Читати: requirements §2–4 за наведеними FR/AC/BR/GR, §6.1–6.4, 6.6–6.8, 6.11, §8 за D-ID; architecture §4.5, §5.2–5.4, 6.2–6.4, 7.3; API §3 потрібні schemas, §4 тільки названі operations, §5/6/7/8 за застосовністю; traceability за test ID; план §4 M09, §5.2, §6.
- STOP: M08 не прийнято; A01 draft не збережено/не reviewed або Skill v1 ще не зафіксовано перед рештою M09.

### M10 — Own Applications, detail/history and Dashboard base

- Мета: Own Applications, detail/history and Dashboard base.
**Група:** SIM-S05. **FR primary:** FR-13, FR-15, FR-27. **Cross/support:** FR-10, FR-12, FR-16, FR-17, FR-19, FR-20, FR-22, FR-23.
- US: US-05, US-06, US-07, US-08.
- AC: AC-05.1, AC-05.2, AC-06.1, AC-06.5, AC-06.6, AC-06.7, AC-06.8, AC-06.9, AC-07.1, AC-07.4, AC-07.5, AC-08.2, AC-08.3, LR1-AC-07, LR1-AC-12, LR1-AC-13.
- BR/GR: BR-02, BR-03, BR-04, BR-05, BR-06, BR-07, BR-08, GR-02, GR-03, GR-04, GR-05, GR-06, GR-07, GR-08.
- Технічні рішення LR1: LR1-D-12, LR1-D-14, LR1-D-22, LR1-D-34, LR1-D-39, LR1-D-40, LR1-D-43, LR1-D-48, LR1-D-65, LR1-D-66, LR1-D-70, LR1-D-72, LR1-D-82, LR1-D-84, LR1-D-85, LR1-D-88.
- API: API-10, API-11, API-24.
- Сутності: Application, Application Status History, Internship, Internship Status History, Company, Accepted Notification, Student Profile.
- Залежності: M08, M09; both history repos established M04/M08; API-24 complete only after M13 notification read model, not an M13->M10 cycle.
- Дозволені модулі/тести (гранична множина): `app/api/applications.py`, `app/api/notifications.py`, `app/services/applications.py`, `app/services/notifications.py`, `app/data/applications.py`, `app/data/history.py`, `app/data/notifications.py`, `app/api/schemas.py`, `tests/api/test_own_applications.py`, `tests/repository/test_history.py`. Спільні файли — тільки після окремого погодження.
- Мінімальні тематичні перевірки: LR2-T18. Existing future_test_id: TC-AC-06.1-API, TC-AC-06.5-API, TC-AC-06.6-API, TC-AC-06.7-API, TC-AC-06.8-API, TC-AC-06.9-API, AT-01, AT-02, AT-03, AT-04, AUDIT-01, CLK-02.
- Критерій завершення: Own list/detail/history, consistent representation; no GET mutation; correct current state/order; Dashboard own summary; final unread fields M13. FR-27 joint acceptance with all writer slices and M14.
- Читати: requirements §2–4 за наведеними FR/AC/BR/GR, §6.1, 6.6–6.8, 6.11, §8 за D-ID; architecture §4.5, §5.2–5.4, 6.2, 6.4; API §3 потрібні schemas, §4 тільки названі operations, §5/6/7/8 за застосовністю; traceability за test ID; план §4 M10, §5.2, §6.
- STOP: M08/M09 не прийняті; не оголошувати API-24 завершеним до M13.

### M11 — Candidates read projection

- Мета: Candidates read projection.
**Група:** SIM-S06. **FR primary:** FR-21. **Cross/support:** FR-05, FR-18.
- US: US-01, US-08.
- AC: AC-01.4, AC-08.1, AC-08.4, AC-08.6, AC-08.7, LR1-AC-10, LR1-AC-11.
- BR/GR: BR-01, BR-04, BR-05, BR-06, BR-07, GR-03, GR-04, GR-05, GR-06, GR-07, GR-08.
- Технічні рішення LR1: LR1-D-11, LR1-D-15, LR1-D-22, LR1-D-33, LR1-D-47, LR1-D-76, LR1-D-85, LR1-D-86, LR1-D-88.
- API: API-22.
- Сутності: Application, Internship, Company, Student Profile.
- Залежності: M02, M03, M04, M08, M09; current Profile; no notification dependency.
- Дозволені модулі/тести (гранична множина): `app/api/applications.py`, `app/api/schemas.py`, `app/services/applications.py`, `app/data/applications.py`, `tests/api/test_candidates.py`. Спільні файли — тільки після окремого погодження.
- Мінімальні тематичні перевірки: LR2-T19. Existing future_test_id: TC-AC-08.1-API, TC-AC-08.4-API, TC-AC-08.6-API, TC-AC-08.6, DT-12, PRIV-01, PRIV-02.
- Критерій завершення: Exactly seven fields; live Profile, hidden Draft, separate read-only Withdrawn, own Company only; unauthorized role denied and scoped foreign 404.
- Читати: requirements §2–4 за наведеними FR/AC/BR/GR, §6.1, 6.6, 6.8, 6.11, §8 за D-ID; architecture §4.5, §4.5, 5.2–5.4; API §3 потрібні schemas, §4 тільки названі operations, §5/6/7/8 за застосовністю; traceability за test ID; план §4 M11, §5.2, §6.
- STOP: Немає own company/profile dependency або whitelist не підтверджено.

### M12 — Company state commands A05–09 (including atomic Accepted notice)

- Мета: Company state commands A05–09 (including atomic Accepted notice).
**Група:** SIM-S06. **FR primary:** FR-22. **Cross/support:** FR-20, FR-23, FR-27.
- US: US-06, US-08.
- AC: AC-06.3, AC-06.8, AC-08.2, AC-08.3, AC-08.5, AC-08.8, LR1-AC-10, LR1-AC-12, LR1-AC-13.
- BR/GR: BR-03, BR-04, BR-05, BR-06, BR-07, BR-08, GR-02, GR-03, GR-04, GR-05, GR-06, GR-07, GR-08.
- Технічні рішення LR1: LR1-D-10, LR1-D-12, LR1-D-22, LR1-D-43, LR1-D-55, LR1-D-58, LR1-D-62, LR1-D-65, LR1-D-66, LR1-D-70, LR1-D-72, LR1-D-73, LR1-D-74, LR1-D-80, LR1-D-86, LR1-D-87.
- API: API-23.
- Сутності: Application, Application Status History, Internship, Company, Student Profile, Accepted Notification.
- Залежності: M08–M11; both history and notification repository write path implemented within this slice before accepting A08.
- Дозволені модулі/тести (гранична множина): `app/api/applications.py`, `app/api/schemas.py`, `app/services/applications.py`, `app/data/applications.py`, `app/data/history.py`, `app/data/notifications.py`, `tests/api/test_candidate_status.py`, `tests/repository/test_application_tx.py`, `tests/concurrency/test_application_races.py`. Спільні файли — тільки після окремого погодження.
- Мінімальні тематичні перевірки: LR2-T19, LR2-T20. Existing future_test_id: TC-AC-08.2-API, TC-AC-08.3-API, TC-AC-08.5-API, MAT-APP-23, MAT-APP-34, MAT-APP-36, MAT-APP-45, MAT-APP-46, STALE-01, CT-03, CLOSED-07, PLACES-01, NT-01, NT-02, AT-05.
- Критерій завершення: All 5 Company transitions with expected_status, own visible row and same internship, stale/terminal denied, no Places cap, Closed does not block; Accepted+history+unique notice same TX, no intermediate commit. A08 not accepted until notice atomicity passes.
- Читати: requirements §2–4 за наведеними FR/AC/BR/GR, §6.1–6.3, 6.6–6.8, 6.11, §8 за D-ID; architecture §4.5, §5.2–5.4, 6.4, 7.5; API §3 потрібні schemas, §4 тільки названі operations, §5/6/7/8 за застосовністю; traceability за test ID; план §4 M12, §5.2, §6.
- STOP: Немає атомарного write path history/notice; не приймати A08 із окремим commit notification.

### M13 — Accepted Notification read/mark-read + Dashboard final

- Мета: Accepted Notification read/mark-read + Dashboard final.
**Група:** SIM-S06. **FR primary:** FR-23. **Cross/support:** FR-13, FR-15, FR-27.
- US: US-08.
- AC: AC-08.8, LR1-AC-12.
- BR/GR: BR-06, BR-07, BR-08, GR-04.
- Технічні рішення LR1: LR1-D-16, LR1-D-40, LR1-D-52, LR1-D-58, LR1-D-65, LR1-D-70, LR1-D-72, LR1-D-73, LR1-D-80, LR1-D-84, LR1-D-86, LR1-D-88.
- API: API-24, API-25.
- Сутності: Accepted Notification, Application, Student Profile, Internship, Company.
- Залежності: M10 dashboard base, M12 atomic notification write path.
- Дозволені модулі/тести (гранична множина): `app/api/notifications.py`, `app/api/schemas.py`, `app/services/notifications.py`, `app/data/notifications.py`, `app/data/applications.py`, `tests/api/test_notifications.py`, `tests/repository/test_notification_persistence.py`. Спільні файли — тільки після окремого погодження.
- Мінімальні тематичні перевірки: LR2-T20. Existing future_test_id: TC-AC-08.8-API, NT-01, NT-02, NT-03, NT-04, NT-05, NT-06, NT-07, REC-MR.
- Критерій завершення: Unread count/latest deterministic, own mark-read idempotent and explicit, read-only GET, foreign/role checks; restart and dashboard response; notification creation not duplicated here.
- Читати: requirements §2–4 за наведеними FR/AC/BR/GR, §6.1, 6.6–6.8, 6.11, §8 за D-ID; architecture §4.5, §5.2–5.4, 6.4, 7.5; API §3 потрібні schemas, §4 тільки названі operations, §5/6/7/8 за застосовністю; traceability за test ID; план §4 M13, §5.2, §6.
- STOP: M10/M12 не прийнято або пропонується повторне створення notification.

### M14 — Наскрізні guards, recovery, maintenance, regression

- Мета: Наскрізні guards, recovery, maintenance, regression.
**Група:** CROSS. **FR primary:** —. **Cross/support:** FR-01, FR-02, FR-03, FR-04, FR-05, FR-06, FR-07, FR-08, FR-09, FR-10, FR-11, FR-12, FR-13, FR-14, FR-15, FR-16, FR-17, FR-18, FR-19, FR-20, FR-21, FR-22, FR-23, FR-27.
- US: US-05, US-07, US-08, US-10.
- AC: AC-05.1, AC-05.5, AC-05.6, AC-07.1, AC-07.12, AC-07.9, AC-08.3, AC-08.8, AC-10.1, AC-10.3, AC-10.5, LR1-AC-01, LR1-AC-02, LR1-AC-14.
- BR/GR: BR-01, BR-02, BR-03, BR-04, BR-05, BR-06, BR-07, BR-08, GR-01, GR-02, GR-03, GR-04, GR-05, GR-06, GR-07, GR-08.
- Технічні рішення LR1: LR1-D-17, LR1-D-22, LR1-D-24, LR1-D-25, LR1-D-26, LR1-D-29, LR1-D-30, LR1-D-37, LR1-D-43, LR1-D-45, LR1-D-65, LR1-D-67, LR1-D-68, LR1-D-69, LR1-D-70, LR1-D-71, LR1-D-72, LR1-D-73, LR1-D-74, LR1-D-75, LR1-D-76, LR1-D-78, LR1-D-79, LR1-D-80, LR1-D-81, LR1-D-82, LR1-D-83, LR1-D-84, LR1-D-85, LR1-D-86, LR1-D-87, LR1-D-88.
- API: API-01; all core checked for regression (not additional routes).
- Сутності: All 9 entities, no new business table.
- Залежності: G2 health first; technical invariants implemented incrementally M01–13; final closure after M13.
- Дозволені модулі/тести (гранична множина): `app/config.py`, `app/clock.py`, `app/data/db.py`, `app/data/uow.py`, `app/data/backup.py`, `app/cli.py`, `app/api/errors.py`, `tests/repository/`, `tests/concurrency/`, `tests/performance/`, `tests/api/ (only scoped patches)`. Спільні файли — тільки після окремого погодження.
- Мінімальні тематичні перевірки: LR2-T01, LR2-T04, LR2-T13, LR2-T16, LR2-T17, LR2-T18, LR2-T19, LR2-T20. Existing future_test_id: HL-01, SQLITE-PREFLIGHT, ISO-01, SECRET-01, CORE-NO-LLM, FK-01, BACKUP-01, RESTORE-01, RBAC-ALL, ERR-01, REC-SG, REC-LI, REC-LO, REC-CA, REC-SU, REC-TR, REC-CI, REC-IT, REC-PA, REC-MR, CLK-01, CLK-02, AUDIT-01, SESSION-RETENTION, CT-05, CT-06.
- Критерій завершення: Not a new product slice: foundational invariants already in relevant writes; final regression, all routes, backup/restore/CLI maintenance, unknown commit, safety, baseline evidence. Full 74 matrix/expanded race/perf/fault suite LR3, no deferral of normative implementation.
- Читати: requirements §2–4 за наведеними FR/AC/BR/GR, §5, 6.3, 6.6–6.11, §8 за D-ID; architecture §4.5, §5.2–5.4, 6.1–6.5, 9; API §3 потрібні schemas, §4 тільки названі operations, §5/6/7/8 за застосовністю; traceability за test ID; план §4 M14, §5.2, §6.
- STOP: Не всі M01–13 прийнято для фінального gate; виправляти конкретний дефект, не весь проєкт одним diff.

## Спеціальні gates та точність трасування

### Experiment boundary (M07)
Джерела: план §8, API-07 §4 і CatalogueQuery §3.1, LR2-T08. До експерименту заморозити спільний контракт і нейтральні тести, виконати жеребкування, зафіксувати базу. AI дозволено лише для призначеного AI-предиката company_id або work_format після фактичного розподілу; другий не генерувати, не надавати псевдокод чи solution hints. None означає omission, exact typed match; деталі лише у плані/API. Обидві реалізації незалежні, first/final snapshots, фактичні час/тести/правки/AI calls. До завершення обох — STOP для AND integration, після приймання обох — окремий погоджений M07 integration task. Не розкривати no-AI рішення в selection probe. Skill active yes/no або N/A, без вигаданих метрик.

### M09 / A01 — bounded controlled AI patch
Читати план §7, requirements §6.2.2 (A01), §6.3, §6.6–6.8, §6.11; architecture §6.4, §7.3; API-13 §4, StudentApplicationStatusCommand §3, §5/8; CSV MAT-APP-12, TC-AC-05.5-API, TC-AC-05.6-API, DT-10, CT-02, CT-05, CLOSED-04, AT-05, REC-SU; LR2-T16. API-13: POST `/api/v1/students/me/applications/{reference}/status-commands`, тільки A01; expected_status Draft, target_status Submitted. Контрольні точки, не дубль контракту: власник/Student, current expected status, Published/deadline Europe/Kyiv/pair, conditional update + same reference + submitted_at + один history event у TX, без notification; denied/rollback/unknown outcome за API. Точні response/error fields читати в API. До патча M08, UoW/clock/lookup/schema/history готові й прийняті; не реалізовувати A01 в M08. Погодити рівно потрібні з п’яти файлів: `app/api/applications.py`, `app/services/applications.py`, `app/data/applications.py`, `tests/api/test_application_status.py`, `tests/repository/test_application_tx.py`. Якщо потрібен інший — STOP/нове погодження. Не включати A02–04. Після plan approval, diff safety, pytest/Ruff і максимум двох repair attempts людина зберігає перший змістовний AI-draft (включно з AI fixes) як lab02-ai-draft або patch з base hash ДО людського редагування. Незалежний review та фактичні accepted/changed/rejected; не вигадувати дефект. Skill v1 — щонайменше одна реальна зміна з обґрунтуванням, окремий людський commit, до решти M09. STOP після A01 для evidence/review; не продовжувати автоматично.

### TC-LR2-01 — read reason vs write error
API-08 read reason `CLOSED`, відповідний write error `APPLY_CLOSED` (API-09/API-13 за умовами контракту). Історичний TR-0160 / CLOSED-02 зберегти; перед прив’язуванням виконаного тесту окрема контрольована документаційна поправка з old/new/reason/source, людським прийманням; не змінювати expected_result у implementation diff. Показати це reviewer до M06; до уточнення не ставити PASS для суперечливого trace row. Для API-11 submit_block_reason також використовувати read enum згідно з контрактом. Див. план §5.3, API §3/4, CSV.

### Інтеграційні межі
M06 використовує persisted Application fixtures, M08 повторно використовує guard; API-07 завершено після M07, API-11 після M10, API-13 після решти M09, API-24 після M13. M12 Accepted+history+notice atomic, M13 читає/mark-read, не створює notification повторно. M14 — final regression/maintenance, не новий продуктовий FR. Зміни нормативної бази/Skill — окрема людська задача, не scope цього Skill.

### M15 — AI-assisted technical task triage / FR-LR4-T01

- Лише US-LR4-C01, AC-LR4-C01.1–10 у requirements §17, architecture §16, API-27 POST /api/v1/companies/me/internships/{internship_id}/triage, TR-0371 і далі для цієї FR. Вибери одне підзавдання, звузь список до потрібних файлів.
- M15-RULE (AC .3–.6) — app/ai/schemas.py, app/ai/rules.py, app/ai/cards.py, data/category_cards.json, tests/unit/test_triage_rules.py. Лише DEV і §2 для налаштування.
- M15-HTTP (AC .1–.2, .7, .10) — app/api/triage.py, app/services/triage.py, tests/api/test_triage.py. Лише з окремим явним погодженням спільних файлів app/main.py і app/config.py. Перевір 401/403/404/422 і нуль спроб до успішного доступу компанії-власника.
- M15-PROVIDER (AC .7–.8) — app/ai/adapter.py, app/ai/base.py, app/ai/prompts.py, tests/unit/test_triage_provider.py. M15-AGENT (AC .9) — app/ai/agent.py, tests/unit/test_triage_agent.py. Лише локальний mock/disabled, ліміти та fallback за API-27.
- Заборонено змінювати API-26, існуючі workflow, схему, бізнес-дані, інші тести й еталони. Не передавай ID прикладів/еталони до алгоритмів. Без мережі, секретів та довільних інструментів. До контролю потрібен Git freeze правил, карток і prompt.
- Команди з кореня через .\.venv-lr3\Scripts\python.exe -m pytest -q tests/unit/test_triage_rules.py та аналогічно для конкретного створеного файла. Для інтеграції виконай повний pytest -q і Ruff за SKILL.md цим інтерпретатором.
- Review checklist — перевір diff і allowlist, AC та фактичні pytest node IDs, нуль викликів без доступу, точні картки, межі спроб, read-only UoW і порівняння повних знімків SQLite до/після включно з last_rejection_comment, історіями й суміжними записами. Надай SHA, команди, очищені логи, час, warnings, exit і межі покриття. Автор записує рішення в ai-log, незалежний рецензент повторює перевірку.

#### M15-SEM — Structurally valid but semantically incorrect suggestion

Лише tests/api/test_triage_semantics.py, AC-LR4-C01.10. PENDING до API-27 і MockLLM. Для власної практики з косметичним дефектом frontend/low передай через MockLLM валідні account/high та український summary. Очікуй HTTP 200, незмінені мітки mock, source=mock, provider_calls=1, fallback_used=false, error_code=null, needs_review=true та ідентичні дані до і після. Марко перевіряє всі твердження й порівнює з invalid_output для пошкодженого JSON. Не позначай як PASS без прогону.
