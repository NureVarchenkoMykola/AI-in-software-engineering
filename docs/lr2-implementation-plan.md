# LR2 — Implementation Preparation Plan (LR2-INT-02)

**Статус:** BASELINE PREPARED — PENDING INSTRUCTOR APPROVAL AND SKILL V0 REVIEW.

Дата 30.11.2026 · Student Internship Manager · нормативні джерела: [requirements v0.6](requirements.md), [architecture v0.3](architecture.md), [API v0.2](api-contract.md), [traceability](traceability.csv), SRS v1.1. Ці документи, а не цей план, визначають бізнес-поведінку. Методичка ЛР2 §1–7 і додатки А–Б задають процес. Усі програмні тести, Ruff, Codex activation, experiment — NOT RUN. HUMAN REVIEW NOT VERIFIED. Instructor approval §Б.5 — OPEN.

## 1. Погоджені рішення LR2-Q01–16

- LR2-Q01: Змістово звірити локальні та tagged GitHub файли — VERIFIED, див. baseline-reconciliation.md.
- LR2-Q02: Відновити CSV механічно, усі TR-ID/expected results збережено — VERIFIED.
- LR2-Q03: HUMAN REVIEW NOT VERIFIED; не приписувати виконане рев’ю.
- LR2-Q04: lb1/ історичний snapshot; docs/ canonical.
- LR2-Q05: Тема погоджена, масштаб/зрізи викладачем OPEN.
- LR2-Q06: Повні 24 core FR у ЛР2.
- LR2-Q07: Backend + Swagger UI; frontend поза ЛР2, UI AC окремо.
- LR2-Q08: Шість груп SIM-S01–S06 team APPROVED; instructor OPEN.
- LR2-Q09: Python 3.12 + FastAPI/Pydantic/SQLite sqlite3/pytest/Ruff; lock після реальної перевірки. Історичне рішення замінено LR2-D-01.
- LR2-D-01: цільова гілка Python 3.14. На комп’ютері одного учасника перевірено Python 3.14.5 і SQLite 3.50.4 у середовищі Windows, Visual Studio Code, OpenAI Codex. Сумісність повного набору залежностей — NOT VERIFIED. SQLite runtime preflight — NOT RUN. Для SQLite 3.50.4 використовувати DELETE journal mode, доки не підтверджено наявність виправлення WAL-reset bug. Погодження викладачем масштабу та декомпозиції ЛР2 — OPEN.
- LR2-Q10: SQLite runtime preflight обов’язковий.
- LR2-Q11: OpenAI Codex implementation, ChatGPT analysis/documentation.
- LR2-Q12: Skill internship-slice.
- LR2-Q13: Обмежений AI patch A01 Draft→Submitted після M08 у M09.
- LR2-Q14: Два співмірні exact catalogue predicates; жеребкування на реальному експерименті.
- LR2-Q15: Git-теги, реальні команди й очищені логи.
- LR2-Q16: Реальні програмні/тестові зміни та людське рев’ю кожного; без розподілу зараз.

## 2. Scope, масштаб і структура

FR-01–23, FR-27 (24 FR); US-01–08, US-10 (9 US); 69 base + 14 supplemental AC; 24 продуктові REST operations API-02–25 + API-01 health; CLI staff provisioning FR-04, backup/restore технічні команди. Дев’ять сутностей, 68 атрибутів. 9 Application та 5 Internship transitions. FR-24–26 / API-26 / US-09 — ЛР4; AI provider не потрібний для core. UI-only й strict real-time SR-05 окремо, не вважати Swagger підтвердженням. Відсутні нові FR або API.

Методичка §Б.1/Б.5: 3–6 зрізів, приблизно 1–2 FR та 3–5 файлів на маленький diff; інший проєкт — орієнтир 8–15 основних файлів, 12–20 сценаріїв і погодження до lab02-skill-v0. У нас шість macro-груп і 14 підзрізів; M14 не нова користувацька функція, а інтеграційний контроль. 20 тематичних сценаріїв містять параметризовані позитивні/негативні випадки, а не рівно 20 test functions. Архітектура v0.3 §4 передбачає близько 28 core Python-модулів (без __init__, тестів і ЛР4), тобто більше за навчальний орієнтир. Причина — три ролі, auth/CLI, два lifecycle, privacy/notification, UoW і backup; не перетворювати їх на окремі сервіси/мікросервіси. Створювати лише потрібні модулі при фактичній роботі; не додавати порожні файли чи нові шари. Реальний diff 3–5 необхідних файлів за можливості; macro/subslice allowlist — ширша верхня межа, не дозвіл змінити все. Якщо 3–5 не вистачає, розділити патч за вертикальними перевірюваними результатами або пояснити й погодити виняток. Масштаб, time budget і відхилення потребують погодження викладачем.

### 2.1 Цільове дерево (ще не створено в GitHub)

```text
repository/
  lb1/                         # historical, unchanged
  pract 1-2/                   # historical SRS v1.1 and practical work
  docs/
    requirements.md            # canonical v0.6 + status overlay
    architecture.md            # canonical v0.3
    api-contract.md             # canonical v0.2
    traceability.csv            # repaired 370 × 23, NOT RUN
    ai-log.md
    lab-01.md                   # historical body + evidence caveat
    baseline-reconciliation.md
    lr2-implementation-plan.md
    lab-02.md                   # future 2–4 page report
    experiment-lr2.csv           # future actual observations
    evidence/                   # future sanitized logs, review/diff evidence
  .agents/skills/internship-slice/
    SKILL.md                    # future, not produced now
    references/slices.md        # future
  app/                          # future; only needed core modules
    main.py, config.py, domain.py, security.py, clock.py, cli.py
    api/                        # dependencies, errors, schemas, auth, profile, internships, applications, notifications
    services/                   # auth, profile, internships, applications, notifications
    data/                       # db, uow, accounts, profiles, internships, applications, history, notifications, backup
  tests/                        # future conftest.py; unit, repository, api, concurrency, performance
  README.md, requirements-lock.txt, .gitignore
  pyproject.toml, .env.example  # only if needed; no secrets
```

`audit/` у локальному пакеті — документальні докази звірки, не нормативне дублювання. За потреби перенести їх в docs/evidence/ окремим документаційним commit, після перегляду. Не переносити робочу БД, .venv, .env, паролі, токени, персональні дані.

## 3. Макрогрупи: нормативна карта та критерії

Для груп використано основні FR; підтримуючі cross-FR не означають повторне повне приймання. US та AC з §3–4.2 requirements; додаткові D — обґрунтовані посилання на §6.9–11/§8. Тести — наявні `future_test_id`, статус NOT RUN. Повні expected results зберігає CSV.

### SIM-S01 — Реєстрація, автентифікація та доступ

- Primary FR: FR-01, FR-02, FR-03, FR-04. Cross/supporting: FR-05. Підзрізи: M01 M02.
- US: US-01, US-07, US-08, US-10. AC: AC-01.4, AC-07.11, AC-08.1, AC-10.1, AC-10.2, AC-10.3, AC-10.4, AC-10.5, LR1-AC-01, LR1-AC-02, LR1-AC-03, LR1-AC-04, LR1-AC-14.
- BR/GR: BR-01, BR-03, BR-04, BR-05, BR-06, BR-07, BR-08, GR-01, GR-02, GR-03, GR-04, GR-05, GR-06, GR-08. Relevant LR1-D: LR1-D-04, LR1-D-05, LR1-D-06, LR1-D-07, LR1-D-08, LR1-D-09, LR1-D-17, LR1-D-22, LR1-D-30, LR1-D-32, LR1-D-35, LR1-D-36, LR1-D-37, LR1-D-38, LR1-D-41, LR1-D-47, LR1-D-64, LR1-D-67, LR1-D-69, LR1-D-71, LR1-D-72, LR1-D-73, LR1-D-74, LR1-D-76, LR1-D-78, LR1-D-80, LR1-D-82, LR1-D-83, LR1-D-85, LR1-D-86.
- API: API-02, API-03, API-04; FR-04 CLI (no REST), API-02 public denial.
- Сутності: Company, Session, Student Profile, User Account.
- Залежності: G2 foundation.
- Межі файлів: app/api/auth.py; app/api/dependencies.py; app/api/errors.py; app/api/schemas.py; app/cli.py; app/clock.py; app/data/accounts.py; app/data/profiles.py; app/security.py; app/services/auth.py; tests/api/test_auth.py; tests/api/test_rbac.py; tests/repository/test_auth_tx.py; tests/unit/test_cli.py. Для окремого diff — тільки релевантна підмножина.
- Тематичні приймальні тести: LR2-T02, LR2-T03, LR2-T04, LR2-T05. Future IDs: AUTH-01, AUTH-02, CLI-01, CLI-02, CLI-PUBLIC-DENY, CLK-01, CT-06, DT-01, DT-02, DT-03, DT-04, DT-14, RBAC-ALL, SESSION-RETENTION, SG-02, TC-AC-10.1-API, TC-AC-10.2-API.
- Критерій завершення: Атомарний Signup, серверний RBAC і staff CLI; security/session invariant. Позитивні та негативні сценарії відповідних M перевірені, зміни прийнято людиною. Статус зараз NOT RUN.

### SIM-S02 — Профіль студента

- Primary FR: FR-05. Cross/supporting: FR-03. Підзрізи: M03.
- US: US-01, US-05, US-07. AC: AC-01.1, AC-01.2, AC-01.3, AC-01.4, AC-01.5, AC-01.6, LR1-AC-05, LR1-AC-07, LR1-AC-09, LR1-AC-14.
- BR/GR: BR-01, BR-02, BR-03, BR-04, BR-05, BR-06, BR-07, BR-08, GR-01, GR-02, GR-03, GR-04, GR-05, GR-07, GR-08. Relevant LR1-D: LR1-D-07, LR1-D-17, LR1-D-18, LR1-D-22, LR1-D-30, LR1-D-31, LR1-D-32, LR1-D-33, LR1-D-46, LR1-D-47, LR1-D-51, LR1-D-56, LR1-D-76, LR1-D-79, LR1-D-80, LR1-D-86.
- API: API-05, API-06.
- Сутності: Session, Student Profile, User Account.
- Залежності: SIM-S01.
- Межі файлів: app/api/profile.py; app/api/schemas.py; app/data/profiles.py; app/services/profile.py; tests/api/test_profile.py; tests/unit/test_validation.py. Для окремого diff — тільки релевантна підмножина.
- Тематичні приймальні тести: LR2-T06. Future IDs: DT-05, DT-06, DT-07, LWW-01, PT-01, PT-02, PT-05, PT-08, PT-12, PT-13, TC-AC-01.1-API, TC-AC-01.2-API, TC-AC-01.3-API, TC-AC-01.4-API, TC-AC-01.5-API.
- Критерій завершення: Читання/часткове редагування лише own Profile; resultant validation. Позитивні та негативні сценарії відповідних M перевірені, зміни прийнято людиною. Статус зараз NOT RUN.

### SIM-S03 — Практики, модерація та Closed

- Primary FR: FR-16, FR-18, FR-17, FR-19, FR-20. Cross/supporting: FR-03, FR-27. Підзрізи: M04 M05.
- US: US-04, US-05, US-07, US-08. AC: AC-04.4, AC-05.1, AC-05.5, AC-05.6, AC-07.1, AC-07.10, AC-07.11, AC-07.12, AC-07.13, AC-07.14, AC-07.15, AC-07.2, AC-07.3, AC-07.4, AC-07.5, AC-07.6, AC-07.7, AC-07.8, AC-07.9, AC-08.5, LR1-AC-07, LR1-AC-08, LR1-AC-09, LR1-AC-14.
- BR/GR: BR-01, BR-02, BR-03, BR-04, BR-05, BR-06, BR-07, BR-08, GR-01, GR-02, GR-03, GR-04, GR-05, GR-06, GR-07, GR-08. Relevant LR1-D: LR1-D-04, LR1-D-05, LR1-D-06, LR1-D-10, LR1-D-12, LR1-D-13, LR1-D-17, LR1-D-20, LR1-D-21, LR1-D-22, LR1-D-30, LR1-D-39, LR1-D-43, LR1-D-44, LR1-D-49, LR1-D-50, LR1-D-53, LR1-D-54, LR1-D-56, LR1-D-57, LR1-D-59, LR1-D-61, LR1-D-65, LR1-D-66, LR1-D-69, LR1-D-70, LR1-D-72, LR1-D-74, LR1-D-77, LR1-D-79, LR1-D-80, LR1-D-81, LR1-D-86, LR1-D-87.
- API: API-14, API-15, API-16, API-17, API-18, API-19, API-20, API-21.
- Сутності: Company, Internship, Internship Status History, Session, User Account.
- Залежності: SIM-S01.
- Межі файлів: app/api/internships.py; app/api/schemas.py; app/data/history.py; app/data/internships.py; app/services/internships.py; tests/api/test_internships.py; tests/api/test_moderation.py; tests/concurrency/test_internship_races.py; tests/repository/test_internship_tx.py; tests/unit/test_internship_states.py. Для окремого diff — тільки релевантна підмножина.
- Тематичні приймальні тести: LR2-T10, LR2-T11, LR2-T12, LR2-T13. Future IDs: AT-01, CLOSED-08, CT-04, DT-08, DT-13, LWW-03, MAT-INT-12, MAT-INT-23, MAT-INT-24, MAT-INT-35, MAT-INT-42, MAT-INT-51, MOD-03, MOD-04, PT-07, PT-12, PT-14, TC-AC-07.1-API, TC-AC-07.10-API, TC-AC-07.12-API, TC-AC-07.13-API, TC-AC-07.2-API, TC-AC-07.3-API, TC-AC-07.8-API.
- Критерій завершення: 5 переходів Internship, own management, snapshot/revision; Closed cross-guard після S05/S06. Позитивні та негативні сценарії відповідних M перевірені, зміни прийнято людиною. Статус зараз NOT RUN.

### SIM-S04 — Каталог, пошук і деталі

- Primary FR: FR-06, FR-08, FR-07. Cross/supporting: FR-09, FR-20. Підзрізи: M06 M07.
- US: US-02, US-03, US-04, US-05. AC: AC-02.1, AC-02.2, AC-02.3, AC-02.4, AC-02.5, AC-02.6, AC-02.7, AC-03.1, AC-03.2, AC-03.3, AC-03.4, AC-03.5, AC-03.6, AC-04.1, AC-04.2, AC-04.3, AC-04.4, AC-04.5, AC-05.6, LR1-AC-06.
- BR/GR: BR-01, BR-03, BR-04, BR-05, BR-06, BR-07, BR-08, GR-02, GR-03, GR-04, GR-05, GR-06, GR-08. Relevant LR1-D: LR1-D-01, LR1-D-10, LR1-D-18, LR1-D-19, LR1-D-33, LR1-D-46, LR1-D-47, LR1-D-48, LR1-D-53, LR1-D-57, LR1-D-65, LR1-D-76, LR1-D-84, LR1-D-86, LR1-D-88.
- API: API-07, API-08.
- Сутності: Application, Company, Company (read projections), Internship, Session, Student Profile, User Account.
- Залежності: SIM-S01, SIM-S03; persisted Application fixtures.
- Межі файлів: app/api/internships.py; app/api/schemas.py; app/data/applications.py; app/data/internships.py; app/domain.py; app/services/internships.py; tests/api/test_catalogue.py; tests/unit/test_apply_guards.py; tests/unit/test_catalogue_predicates.py. Для окремого diff — тільки релевантна підмножина.
- Тематичні приймальні тести: LR2-T07, LR2-T08, LR2-T09. Future IDs: CLOSED-01, CLOSED-02, DT-10, DT-16, TC-AC-02.1-API, TC-AC-02.3-API, TC-AC-02.4-API, TC-AC-02.6-API, TC-AC-02.7-API, TC-AC-03.1-API, TC-AC-03.2-API, TC-AC-03.3-API, TC-AC-03.4-API, TC-AC-03.5-API, TC-AC-03.6-API, TC-AC-04.1-API, TC-AC-04.2-API, TC-AC-04.3-API, TC-AC-04.4-API, TC-AC-04.5-API.
- Критерій завершення: Published-only, точні read models, фільтри AND, експеримент перед M07 integration. Позитивні та негативні сценарії відповідних M перевірені, зміни прийнято людиною. Статус зараз NOT RUN.

### SIM-S05 — Заявки студента та історія

- Primary FR: FR-09, FR-10, FR-11, FR-12, FR-14, FR-13, FR-15, FR-27. Cross/supporting: FR-16, FR-17, FR-19, FR-20, FR-22, FR-23. Підзрізи: M08 M09 M10.
- US: US-04, US-05, US-06, US-07, US-08. AC: AC-04.2, AC-04.3, AC-04.4, AC-05.1, AC-05.2, AC-05.3, AC-05.4, AC-05.5, AC-05.6, AC-05.7, AC-05.8, AC-06.1, AC-06.2, AC-06.3, AC-06.4, AC-06.5, AC-06.6, AC-06.7, AC-06.8, AC-06.9, AC-07.1, AC-07.4, AC-07.5, AC-07.9, AC-08.2, AC-08.3, LR1-AC-07, LR1-AC-09, LR1-AC-12, LR1-AC-13.
- BR/GR: BR-02, BR-03, BR-04, BR-05, BR-06, BR-07, BR-08, GR-02, GR-03, GR-04, GR-05, GR-06, GR-07, GR-08. Relevant LR1-D: LR1-D-12, LR1-D-14, LR1-D-22, LR1-D-34, LR1-D-39, LR1-D-40, LR1-D-43, LR1-D-47, LR1-D-48, LR1-D-55, LR1-D-56, LR1-D-57, LR1-D-58, LR1-D-62, LR1-D-65, LR1-D-66, LR1-D-67, LR1-D-68, LR1-D-69, LR1-D-70, LR1-D-72, LR1-D-73, LR1-D-74, LR1-D-80, LR1-D-82, LR1-D-84, LR1-D-85, LR1-D-86, LR1-D-87, LR1-D-88.
- API: API-09, API-10, API-11, API-12, API-13, API-24.
- Сутності: Accepted Notification, Application, Application Status History, Company, Internship, Internship Status History, Session, Student Profile.
- Залежності: SIM-S01, SIM-S03, SIM-S04; S02 не є prerequisite для Apply.
- Межі файлів: app/api/applications.py; app/api/notifications.py; app/api/schemas.py; app/data/applications.py; app/data/history.py; app/data/notifications.py; app/domain.py; app/services/applications.py; app/services/notifications.py; tests/api/test_application_status.py; tests/api/test_applications.py; tests/api/test_own_applications.py; tests/concurrency/test_application_races.py; tests/repository/test_application_tx.py; tests/repository/test_history.py; tests/unit/test_application_states.py. Для окремого diff — тільки релевантна підмножина.
- Тематичні приймальні тести: LR2-T09, LR2-T14, LR2-T15, LR2-T16, LR2-T17, LR2-T18. Future IDs: AT-01, AT-02, AT-03, AT-04, AT-05, AUDIT-01, CLK-02, CLOSED-03, CLOSED-04, CLOSED-05, CLOSED-06, CT-01, CT-02, CT-05, DT-10, DT-11, FK-01, MAT-APP-11, MAT-APP-12, MAT-APP-27, MAT-APP-37, MAT-APP-47, PT-12, REC-SU, TC-AC-04.2-API, TC-AC-04.3-API, TC-AC-05.1-API, TC-AC-05.2-API, TC-AC-05.3-API, TC-AC-05.4-API, TC-AC-05.5-API, TC-AC-05.6-API, TC-AC-06.1-API, TC-AC-06.2-API, TC-AC-06.3-API, TC-AC-06.4-API, TC-AC-06.5-API, TC-AC-06.6-API, TC-AC-06.7-API, TC-AC-06.8-API, TC-AC-06.9-API.
- Критерій завершення: Create/duplicate, A01–04, own history; спільний FR-27; Dashboard final S06. Позитивні та негативні сценарії відповідних M перевірені, зміни прийнято людиною. Статус зараз NOT RUN.

### SIM-S06 — Кандидати, відбір, Accepted Notification

- Primary FR: FR-21, FR-22, FR-23. Cross/supporting: FR-05, FR-13, FR-15, FR-18, FR-20, FR-27. Підзрізи: M11 M12 M13.
- US: US-01, US-06, US-08. AC: AC-01.4, AC-06.3, AC-06.8, AC-08.1, AC-08.2, AC-08.3, AC-08.4, AC-08.5, AC-08.6, AC-08.7, AC-08.8, LR1-AC-10, LR1-AC-11, LR1-AC-12, LR1-AC-13.
- BR/GR: BR-01, BR-03, BR-04, BR-05, BR-06, BR-07, BR-08, GR-02, GR-03, GR-04, GR-05, GR-06, GR-07, GR-08. Relevant LR1-D: LR1-D-10, LR1-D-11, LR1-D-12, LR1-D-15, LR1-D-16, LR1-D-22, LR1-D-33, LR1-D-40, LR1-D-43, LR1-D-47, LR1-D-52, LR1-D-55, LR1-D-58, LR1-D-62, LR1-D-65, LR1-D-66, LR1-D-70, LR1-D-72, LR1-D-73, LR1-D-74, LR1-D-76, LR1-D-80, LR1-D-84, LR1-D-85, LR1-D-86, LR1-D-87, LR1-D-88.
- API: API-22, API-23, API-24, API-25.
- Сутності: Accepted Notification, Application, Application Status History, Company, Internship, Student Profile.
- Залежності: SIM-S01–05 (потрібні конкретні готові підзрізи).
- Межі файлів: app/api/applications.py; app/api/notifications.py; app/api/schemas.py; app/data/applications.py; app/data/history.py; app/data/notifications.py; app/services/applications.py; app/services/notifications.py; tests/api/test_candidate_status.py; tests/api/test_candidates.py; tests/api/test_notifications.py; tests/concurrency/test_application_races.py; tests/repository/test_application_tx.py; tests/repository/test_notification_persistence.py. Для окремого diff — тільки релевантна підмножина.
- Тематичні приймальні тести: LR2-T19, LR2-T20. Future IDs: AT-05, CLOSED-07, CT-03, DT-12, MAT-APP-23, MAT-APP-34, MAT-APP-36, MAT-APP-45, MAT-APP-46, NT-01, NT-02, NT-03, NT-04, NT-05, NT-06, NT-07, PLACES-01, PRIV-01, PRIV-02, REC-MR, STALE-01, TC-AC-08.1-API, TC-AC-08.2-API, TC-AC-08.3-API, TC-AC-08.4-API, TC-AC-08.5-API, TC-AC-08.6, TC-AC-08.6-API, TC-AC-08.8-API.
- Критерій завершення: Seven-field privacy, A05–09, Accept atomic notification, mark-read/dashboard final. Позитивні та негативні сценарії відповідних M перевірені, зміни прийнято людиною. Статус зараз NOT RUN.

## 4. Підзрізи M01–M14 — детальна карта для майбутнього Skill

API-07, API-11, API-13, API-24 можуть розвиватися в декількох підзрізах; жодна частково реалізована операція не вважається прийнятою до повного контракту. Не використовувати dummy responses. M14 має preliminary G2 health/preflight і final regression, не окремий бізнес-модуль. Primary AC з §3/§4.2 + конкретні AC обраних тестових рядків; cross/support не переносить весь обсяг пов’язаної FR у патч.

### M01 — Student/Company Signup

**Група:** SIM-S01. **FR primary:** FR-01. **Cross/support:** FR-02, FR-04, FR-05.
- US: US-01, US-10.
- AC: AC-01.4, AC-10.1, AC-10.2, AC-10.4, LR1-AC-01, LR1-AC-02, LR1-AC-04.
- BR/GR: BR-01, BR-04, GR-01, GR-03, GR-04, GR-05.
- Технічні рішення LR1: LR1-D-04, LR1-D-05, LR1-D-06, LR1-D-07, LR1-D-17, LR1-D-30, LR1-D-32, LR1-D-38, LR1-D-41, LR1-D-47, LR1-D-64, LR1-D-67, LR1-D-69, LR1-D-72, LR1-D-73, LR1-D-74, LR1-D-76, LR1-D-80, LR1-D-85, LR1-D-86.
- API: API-02.
- Сутності: User Account, Student Profile, Company, Session.
- Залежності: G2 DB/UoW, security, clock; no dependency on Profile endpoint.
- Дозволені модулі/тести (гранична множина): `app/api/auth.py`, `app/api/schemas.py`, `app/services/auth.py`, `app/data/accounts.py`, `app/data/profiles.py`, `app/security.py`, `tests/api/test_auth.py`, `tests/repository/test_auth_tx.py`. Файли спільної схеми/конфігурації лише за явним планом та погодженням; не змінювати docs у реалізаційному патчі.
- Мінімальні тематичні перевірки: LR2-T02, LR2-T03. Existing future_test_id: TC-AC-10.1-API, TC-AC-10.2-API, DT-01, DT-02, DT-03, DT-04, SG-02, CT-06, CLI-PUBLIC-DENY.
- Критерій завершення: Atomic account + role entity + session; staff rejected; no raw credential; duplicate normalized login safe; transaction proof.
- Перед прийняттям: відповідні тести + Ruff виконані, перевірено відсутність несанкціонованих змін, review людиною та Git evidence. NOT RUN.

### M02 — Login, Logout, RBAC, CLI

**Група:** SIM-S01. **FR primary:** FR-02, FR-03, FR-04. **Cross/support:** FR-01.
- US: US-07, US-08, US-10.
- AC: AC-07.11, AC-08.1, AC-10.2, AC-10.3, AC-10.4, AC-10.5, LR1-AC-02, LR1-AC-03, LR1-AC-04, LR1-AC-14.
- BR/GR: BR-01, BR-03, BR-04, BR-05, BR-06, BR-07, BR-08, GR-01, GR-02, GR-03, GR-04, GR-05, GR-06, GR-08.
- Технічні рішення LR1: LR1-D-08, LR1-D-09, LR1-D-17, LR1-D-22, LR1-D-32, LR1-D-35, LR1-D-36, LR1-D-37, LR1-D-38, LR1-D-64, LR1-D-71, LR1-D-73, LR1-D-74, LR1-D-76, LR1-D-78, LR1-D-80, LR1-D-82, LR1-D-83, LR1-D-85, LR1-D-86.
- API: API-03, API-04; CLI.
- Сутності: User Account, Session, Student Profile, Company.
- Залежності: M01; runtime/clock/UoW.
- Дозволені модулі/тести (гранична множина): `app/api/auth.py`, `app/api/dependencies.py`, `app/api/errors.py`, `app/services/auth.py`, `app/data/accounts.py`, `app/security.py`, `app/clock.py`, `app/cli.py`, `tests/api/test_auth.py`, `tests/api/test_rbac.py`, `tests/unit/test_cli.py`. Файли спільної схеми/конфігурації лише за явним планом та погодженням; не змінювати docs у реалізаційному патчі.
- Мінімальні тематичні перевірки: LR2-T04, LR2-T05. Existing future_test_id: AUTH-01, AUTH-02, RBAC-ALL, CLI-01, CLI-02, CLI-PUBLIC-DENY, CLK-01, SESSION-RETENTION, DT-14.
- Критерій завершення: Trusted sessions and role; protected dependencies and service checks; CLI bootstrap/staff only; no public admin endpoint. Later repeat RBAC over all installed routes.
- Перед прийняттям: відповідні тести + Ruff виконані, перевірено відсутність несанкціонованих змін, review людиною та Git evidence. NOT RUN.

### M03 — Own Profile GET/PATCH

**Група:** SIM-S02. **FR primary:** FR-05. **Cross/support:** FR-03.
- US: US-01, US-05, US-07.
- AC: AC-01.1, AC-01.2, AC-01.3, AC-01.4, AC-01.5, AC-01.6, LR1-AC-05, LR1-AC-07, LR1-AC-09, LR1-AC-14.
- BR/GR: BR-01, BR-02, BR-03, BR-04, BR-05, BR-06, BR-07, BR-08, GR-01, GR-02, GR-03, GR-04, GR-05, GR-07, GR-08.
- Технічні рішення LR1: LR1-D-07, LR1-D-17, LR1-D-18, LR1-D-22, LR1-D-30, LR1-D-31, LR1-D-32, LR1-D-33, LR1-D-46, LR1-D-47, LR1-D-51, LR1-D-56, LR1-D-76, LR1-D-79, LR1-D-80, LR1-D-86.
- API: API-05, API-06.
- Сутності: Student Profile, User Account, Session.
- Залежності: M01, M02.
- Дозволені модулі/тести (гранична множина): `app/api/profile.py`, `app/api/schemas.py`, `app/services/profile.py`, `app/data/profiles.py`, `tests/api/test_profile.py`, `tests/unit/test_validation.py`. Файли спільної схеми/конфігурації лише за явним планом та погодженням; не змінювати docs у реалізаційному патчі.
- Мінімальні тематичні перевірки: LR2-T06. Existing future_test_id: TC-AC-01.1-API, TC-AC-01.2-API, TC-AC-01.3-API, TC-AC-01.4-API, TC-AC-01.5-API, DT-05, DT-06, DT-07, PT-01, PT-02, PT-05, PT-08, PT-12, PT-13, LWW-01.
- Критерій завершення: Own six-field projection, initial nulls, merge and resultant required fields; null/[]/omission/no-op/invalid rollback; role isolation.
- Перед прийняттям: відповідні тести + Ruff виконані, перевірено відсутність несанкціонованих змін, review людиною та Git evidence. NOT RUN.

### M04 — Company Internship create/read/PATCH

**Група:** SIM-S03. **FR primary:** FR-16, FR-18. **Cross/support:** FR-17, FR-27, FR-03.
- US: US-05, US-07.
- AC: AC-05.1, AC-07.1, AC-07.10, AC-07.13, AC-07.15, AC-07.2, AC-07.7, LR1-AC-07, LR1-AC-09, LR1-AC-14.
- BR/GR: BR-01, BR-02, BR-03, BR-04, BR-05, BR-06, BR-07, BR-08, GR-01, GR-02, GR-03, GR-04, GR-05, GR-06, GR-07, GR-08.
- Технічні рішення LR1: LR1-D-04, LR1-D-05, LR1-D-06, LR1-D-10, LR1-D-17, LR1-D-20, LR1-D-21, LR1-D-22, LR1-D-30, LR1-D-44, LR1-D-49, LR1-D-50, LR1-D-53, LR1-D-56, LR1-D-69, LR1-D-70, LR1-D-72, LR1-D-77, LR1-D-79, LR1-D-80, LR1-D-86.
- API: API-14, API-15, API-16, API-17.
- Сутності: Company, Internship, Internship Status History, User Account, Session.
- Залежності: M01, M02; initial Internship history repo from DB foundation.
- Дозволені модулі/тести (гранична множина): `app/api/internships.py`, `app/api/schemas.py`, `app/services/internships.py`, `app/data/internships.py`, `app/data/history.py`, `tests/api/test_internships.py`, `tests/repository/test_internship_tx.py`. Файли спільної схеми/конфігурації лише за явним планом та погодженням; не змінювати docs у реалізаційному патчі.
- Мінімальні тематичні перевірки: LR2-T10. Existing future_test_id: TC-AC-07.1-API, TC-AC-07.2-API, TC-AC-07.10-API, TC-AC-07.13-API, DT-08, PT-07, PT-12, LWW-03, AT-01.
- Критерій завершення: Owned draft create with one initial event; 12 allowed fields and partial validation; no status through PATCH; own only, no-op/invalid unchanged; management representation.
- Перед прийняттям: відповідні тести + Ruff виконані, перевірено відсутність несанкціонованих змін, review людиною та Git evidence. NOT RUN.

### M05 — Send, Moderator approve/reject, Close

**Група:** SIM-S03. **FR primary:** FR-17, FR-19, FR-20. **Cross/support:** FR-18, FR-27.
- US: US-04, US-05, US-07, US-08.
- AC: AC-04.4, AC-05.5, AC-05.6, AC-07.11, AC-07.12, AC-07.13, AC-07.14, AC-07.3, AC-07.4, AC-07.5, AC-07.6, AC-07.7, AC-07.8, AC-07.9, AC-08.5, LR1-AC-08, LR1-AC-09.
- BR/GR: BR-01, BR-05, BR-06, BR-07, BR-08, GR-03, GR-04, GR-05, GR-06, GR-08.
- Технічні рішення LR1: LR1-D-10, LR1-D-12, LR1-D-13, LR1-D-20, LR1-D-22, LR1-D-39, LR1-D-43, LR1-D-44, LR1-D-49, LR1-D-54, LR1-D-57, LR1-D-59, LR1-D-61, LR1-D-65, LR1-D-66, LR1-D-70, LR1-D-72, LR1-D-74, LR1-D-77, LR1-D-79, LR1-D-80, LR1-D-81, LR1-D-87.
- API: API-18, API-19, API-20, API-21.
- Сутності: Company, Internship, Internship Status History, User Account, Session.
- Залежності: M04; M06/M08/M09/M12 later prove cross-workflow Closed guards; not a prerequisite cycle.
- Дозволені модулі/тести (гранична множина): `app/api/internships.py`, `app/api/schemas.py`, `app/services/internships.py`, `app/data/internships.py`, `app/data/history.py`, `tests/api/test_moderation.py`, `tests/unit/test_internship_states.py`, `tests/concurrency/test_internship_races.py`. Файли спільної схеми/конфігурації лише за явним планом та погодженням; не змінювати docs у реалізаційному патчі.
- Мінімальні тематичні перевірки: LR2-T11, LR2-T12, LR2-T13. Existing future_test_id: TC-AC-07.3-API, TC-AC-07.8-API, TC-AC-07.12-API, MAT-INT-12, MAT-INT-42, MAT-INT-23, MAT-INT-24, MAT-INT-35, MAT-INT-51, PT-14, DT-13, CT-04, MOD-03, MOD-04, CLOSED-08.
- Критерій завершення: All 5 Internship transitions, snapshot/revision/comment, stale known vs unknown cycle, owner/Moderator guards; no candidate data; cross-guards remain integration gate M14.
- Перед прийняттям: відповідні тести + Ruff виконані, перевірено відсутність несанкціонованих змін, review людиною та Git evidence. NOT RUN.

### M06 — Published Catalogue та Internship details

**Група:** SIM-S04. **FR primary:** FR-06, FR-08. **Cross/support:** FR-09, FR-20.
- US: US-02, US-04, US-05.
- AC: AC-02.1, AC-02.2, AC-02.3, AC-02.4, AC-02.5, AC-02.6, AC-02.7, AC-04.1, AC-04.2, AC-04.3, AC-04.4, AC-04.5, AC-05.6.
- BR/GR: BR-01, BR-03, BR-04, BR-05, BR-06, BR-07, BR-08, GR-02, GR-03, GR-04, GR-05, GR-06, GR-08.
- Технічні рішення LR1: LR1-D-01, LR1-D-10, LR1-D-19, LR1-D-47, LR1-D-48, LR1-D-53, LR1-D-57, LR1-D-65, LR1-D-84, LR1-D-86, LR1-D-88.
- API: API-07, API-08.
- Сутності: Internship, Company, Application, Student Profile, User Account, Session.
- Залежності: M02, M04, M05; Application table/read guard from G2 schema, tested with synthetic persisted fixtures; M08 reuses eligibility helper rather than circular service call.
- Дозволені модулі/тести (гранична множина): `app/api/internships.py`, `app/api/schemas.py`, `app/services/internships.py`, `app/data/internships.py`, `app/data/applications.py`, `app/domain.py`, `tests/api/test_catalogue.py`, `tests/unit/test_apply_guards.py`. Файли спільної схеми/конфігурації лише за явним планом та погодженням; не змінювати docs у реалізаційному патчі.
- Мінімальні тематичні перевірки: LR2-T07, LR2-T09. Existing future_test_id: TC-AC-02.1-API, TC-AC-02.3-API, TC-AC-02.4-API, TC-AC-02.6-API, TC-AC-02.7-API, TC-AC-04.1-API, TC-AC-04.2-API, TC-AC-04.3-API, TC-AC-04.4-API, TC-AC-04.5-API, CLOSED-01, CLOSED-02, DT-10.
- Критерій завершення: Published catalogue incl expired; direct Closed detail; Student guard fields with exact enum, C/M absent; no hidden rows. API-07 final filter acceptance M07. API-08 full behavior validated against persisted Application fixtures; no fake can_apply.
- Перед прийняттям: відповідні тести + Ruff виконані, перевірено відсутність несанкціонованих змін, review людиною та Git evidence. NOT RUN.

### M07 — Catalogue search / exact AND filters + experiment

**Група:** SIM-S04. **FR primary:** FR-07. **Cross/support:** FR-06.
- US: US-03.
- AC: AC-03.1, AC-03.2, AC-03.3, AC-03.4, AC-03.5, AC-03.6, LR1-AC-06.
- BR/GR: GR-02, GR-03, GR-05, GR-06.
- Технічні рішення LR1: LR1-D-18, LR1-D-19, LR1-D-33, LR1-D-46, LR1-D-53, LR1-D-57, LR1-D-76, LR1-D-86, LR1-D-88.
- API: API-07.
- Сутності: Internship, Company (read projections), User Account, Session.
- Залежності: M06; before either experimental predicate is implemented/integrated, freeze common contract and fixtures.
- Дозволені модулі/тести (гранична множина): `app/api/internships.py`, `app/api/schemas.py`, `app/services/internships.py`, `app/data/internships.py`, `app/domain.py`, `tests/unit/test_catalogue_predicates.py`, `tests/api/test_catalogue.py`. Файли спільної схеми/конфігурації лише за явним планом та погодженням; не змінювати docs у реалізаційному патчі.
- Мінімальні тематичні перевірки: LR2-T08. Existing future_test_id: TC-AC-03.1-API, TC-AC-03.2-API, TC-AC-03.3-API, TC-AC-03.4-API, TC-AC-03.5-API, TC-AC-03.6-API, DT-16.
- Критерій завершення: Experiment first; both exact predicates integrated only afterward; all q and filters AND; normalized direction/technology, exact format/company_id; C/M query denial, [] and stable order.
- Перед прийняттям: відповідні тести + Ruff виконані, перевірено відсутність несанкціонованих змін, review людиною та Git evidence. NOT RUN.

### M08 — Create Application, Apply guards, duplicate/reapply

**Група:** SIM-S05. **FR primary:** FR-09, FR-10, FR-11. **Cross/support:** FR-20, FR-27.
- US: US-04, US-05, US-06, US-07.
- AC: AC-04.2, AC-04.3, AC-04.4, AC-05.1, AC-05.2, AC-05.3, AC-05.4, AC-05.6, AC-05.7, AC-05.8, AC-07.1, AC-07.9, LR1-AC-07, LR1-AC-13.
- BR/GR: BR-02, BR-03, BR-04, BR-05, BR-06, BR-07, BR-08, GR-02, GR-03, GR-04, GR-05, GR-07, GR-08.
- Технічні рішення LR1: LR1-D-12, LR1-D-14, LR1-D-22, LR1-D-34, LR1-D-39, LR1-D-43, LR1-D-47, LR1-D-48, LR1-D-55, LR1-D-57, LR1-D-58, LR1-D-65, LR1-D-67, LR1-D-68, LR1-D-69, LR1-D-70, LR1-D-72, LR1-D-73, LR1-D-74, LR1-D-80, LR1-D-86.
- API: API-09.
- Сутності: Student Profile, Internship, Application, Application Status History, Company, Session.
- Залежності: M02, M04–M06; reuse common eligibility/pair guard; no Profile completeness dependency; M07 order optional except final end-to-end.
- Дозволені модулі/тести (гранична множина): `app/api/applications.py`, `app/api/schemas.py`, `app/services/applications.py`, `app/data/applications.py`, `app/data/history.py`, `app/domain.py`, `tests/api/test_applications.py`, `tests/repository/test_application_tx.py`, `tests/concurrency/test_application_races.py`. Файли спільної схеми/конфігурації лише за явним планом та погодженням; не змінювати docs у реалізаційному патчі.
- Мінімальні тематичні перевірки: LR2-T09, LR2-T14, LR2-T15. Existing future_test_id: TC-AC-04.2-API, TC-AC-04.3-API, TC-AC-05.1-API, TC-AC-05.2-API, TC-AC-05.3-API, TC-AC-05.4-API, DT-10, DT-11, CT-01, FK-01, AT-01, CLOSED-03.
- Критерій завершення: New Draft or direct Submitted, initial history, correct reference and submission time, active/Accepted unique pair including race; reapply creates new ID; no profile completeness blocker. Precondition for M09: common UoW/history repo and command schema frozen, no A01 implementation.
- Перед прийняттям: відповідні тести + Ruff виконані, перевірено відсутність несанкціонованих змін, review людиною та Git evidence. NOT RUN.

### M09 — Resume/Save/Submit/Withdraw; controlled AI-draft A01

**Група:** SIM-S05. **FR primary:** FR-12, FR-14. **Cross/support:** FR-09, FR-11, FR-20, FR-27.
- US: US-04, US-05, US-06, US-07, US-08.
- AC: AC-04.2, AC-05.5, AC-05.6, AC-05.7, AC-05.8, AC-06.2, AC-06.3, AC-06.4, AC-06.5, AC-06.8, AC-07.9, AC-08.3, LR1-AC-07, LR1-AC-09, LR1-AC-12, LR1-AC-13.
- BR/GR: BR-02, BR-03, BR-04, BR-05, BR-06, BR-07, BR-08, GR-02, GR-03, GR-04, GR-05, GR-07, GR-08.
- Технічні рішення LR1: LR1-D-12, LR1-D-14, LR1-D-22, LR1-D-39, LR1-D-43, LR1-D-48, LR1-D-55, LR1-D-56, LR1-D-57, LR1-D-58, LR1-D-62, LR1-D-65, LR1-D-68, LR1-D-69, LR1-D-70, LR1-D-72, LR1-D-74, LR1-D-80, LR1-D-82, LR1-D-86, LR1-D-87.
- API: API-11, API-12, API-13.
- Сутності: Application, Application Status History, Internship, Student Profile, Session.
- Залежності: M08, M02; common schema, UoW/clock/guard, create/history tests green. M10 finalizes complete API-11 read model. No dependency on M12 acceptance..
- Дозволені модулі/тести (гранична множина): `app/api/applications.py`, `app/api/schemas.py`, `app/services/applications.py`, `app/data/applications.py`, `app/data/history.py`, `tests/api/test_application_status.py`, `tests/repository/test_application_tx.py`, `tests/unit/test_application_states.py`, `tests/concurrency/test_application_races.py`. Файли спільної схеми/конфігурації лише за явним планом та погодженням; не змінювати docs у реалізаційному патчі.
- Мінімальні тематичні перевірки: LR2-T16, LR2-T17. Existing future_test_id: TC-AC-05.5-API, TC-AC-05.6-API, TC-AC-06.2-API, TC-AC-06.3-API, TC-AC-06.4-API, MAT-APP-12, MAT-APP-27, MAT-APP-37, MAT-APP-47, MAT-APP-11, CT-02, CT-05, DT-10, PT-12, AT-03, AT-05, CLOSED-04, CLOSED-05, CLOSED-06, REC-SU.
- Критерій завершення: A01 implemented in first bounded Codex patch then saved/reviewed; Skill v1 commit before subsequent tasks. Remaining resume/save no-op and A02–04; no terminal reopen/delete, scoped guard and history atomic. API-11 complete only after M10.
- Перед прийняттям: відповідні тести + Ruff виконані, перевірено відсутність несанкціонованих змін, review людиною та Git evidence. NOT RUN.

### M10 — Own Applications, detail/history and Dashboard base

**Група:** SIM-S05. **FR primary:** FR-13, FR-15, FR-27. **Cross/support:** FR-10, FR-12, FR-16, FR-17, FR-19, FR-20, FR-22, FR-23.
- US: US-05, US-06, US-07, US-08.
- AC: AC-05.1, AC-05.2, AC-06.1, AC-06.5, AC-06.6, AC-06.7, AC-06.8, AC-06.9, AC-07.1, AC-07.4, AC-07.5, AC-08.2, AC-08.3, LR1-AC-07, LR1-AC-12, LR1-AC-13.
- BR/GR: BR-02, BR-03, BR-04, BR-05, BR-06, BR-07, BR-08, GR-02, GR-03, GR-04, GR-05, GR-06, GR-07, GR-08.
- Технічні рішення LR1: LR1-D-12, LR1-D-14, LR1-D-22, LR1-D-34, LR1-D-39, LR1-D-40, LR1-D-43, LR1-D-48, LR1-D-65, LR1-D-66, LR1-D-70, LR1-D-72, LR1-D-82, LR1-D-84, LR1-D-85, LR1-D-88.
- API: API-10, API-11, API-24.
- Сутності: Application, Application Status History, Internship, Internship Status History, Company, Accepted Notification, Student Profile.
- Залежності: M08, M09; both history repos established M04/M08; API-24 complete only after M13 notification read model, not an M13->M10 cycle.
- Дозволені модулі/тести (гранична множина): `app/api/applications.py`, `app/api/notifications.py`, `app/services/applications.py`, `app/services/notifications.py`, `app/data/applications.py`, `app/data/history.py`, `app/data/notifications.py`, `app/api/schemas.py`, `tests/api/test_own_applications.py`, `tests/repository/test_history.py`. Файли спільної схеми/конфігурації лише за явним планом та погодженням; не змінювати docs у реалізаційному патчі.
- Мінімальні тематичні перевірки: LR2-T18. Existing future_test_id: TC-AC-06.1-API, TC-AC-06.5-API, TC-AC-06.6-API, TC-AC-06.7-API, TC-AC-06.8-API, TC-AC-06.9-API, AT-01, AT-02, AT-03, AT-04, AUDIT-01, CLK-02.
- Критерій завершення: Own list/detail/history, consistent representation; no GET mutation; correct current state/order; Dashboard own summary; final unread fields M13. FR-27 joint acceptance with all writer slices and M14.
- Перед прийняттям: відповідні тести + Ruff виконані, перевірено відсутність несанкціонованих змін, review людиною та Git evidence. NOT RUN.

### M11 — Candidates read projection

**Група:** SIM-S06. **FR primary:** FR-21. **Cross/support:** FR-05, FR-18.
- US: US-01, US-08.
- AC: AC-01.4, AC-08.1, AC-08.4, AC-08.6, AC-08.7, LR1-AC-10, LR1-AC-11.
- BR/GR: BR-01, BR-04, BR-05, BR-06, BR-07, GR-03, GR-04, GR-05, GR-06, GR-07, GR-08.
- Технічні рішення LR1: LR1-D-11, LR1-D-15, LR1-D-22, LR1-D-33, LR1-D-47, LR1-D-76, LR1-D-85, LR1-D-86, LR1-D-88.
- API: API-22.
- Сутності: Application, Internship, Company, Student Profile.
- Залежності: M02, M03, M04, M08, M09; current Profile; no notification dependency.
- Дозволені модулі/тести (гранична множина): `app/api/applications.py`, `app/api/schemas.py`, `app/services/applications.py`, `app/data/applications.py`, `tests/api/test_candidates.py`. Файли спільної схеми/конфігурації лише за явним планом та погодженням; не змінювати docs у реалізаційному патчі.
- Мінімальні тематичні перевірки: LR2-T19. Existing future_test_id: TC-AC-08.1-API, TC-AC-08.4-API, TC-AC-08.6-API, TC-AC-08.6, DT-12, PRIV-01, PRIV-02.
- Критерій завершення: Exactly seven fields; live Profile, hidden Draft, separate read-only Withdrawn, own Company only; unauthorized role denied and scoped foreign 404.
- Перед прийняттям: відповідні тести + Ruff виконані, перевірено відсутність несанкціонованих змін, review людиною та Git evidence. NOT RUN.

### M12 — Company state commands A05–09 (including atomic Accepted notice)

**Група:** SIM-S06. **FR primary:** FR-22. **Cross/support:** FR-20, FR-23, FR-27.
- US: US-06, US-08.
- AC: AC-06.3, AC-06.8, AC-08.2, AC-08.3, AC-08.5, AC-08.8, LR1-AC-10, LR1-AC-12, LR1-AC-13.
- BR/GR: BR-03, BR-04, BR-05, BR-06, BR-07, BR-08, GR-02, GR-03, GR-04, GR-05, GR-06, GR-07, GR-08.
- Технічні рішення LR1: LR1-D-10, LR1-D-12, LR1-D-22, LR1-D-43, LR1-D-55, LR1-D-58, LR1-D-62, LR1-D-65, LR1-D-66, LR1-D-70, LR1-D-72, LR1-D-73, LR1-D-74, LR1-D-80, LR1-D-86, LR1-D-87.
- API: API-23.
- Сутності: Application, Application Status History, Internship, Company, Student Profile, Accepted Notification.
- Залежності: M08–M11; both history and notification repository write path implemented within this slice before accepting A08.
- Дозволені модулі/тести (гранична множина): `app/api/applications.py`, `app/api/schemas.py`, `app/services/applications.py`, `app/data/applications.py`, `app/data/history.py`, `app/data/notifications.py`, `tests/api/test_candidate_status.py`, `tests/repository/test_application_tx.py`, `tests/concurrency/test_application_races.py`. Файли спільної схеми/конфігурації лише за явним планом та погодженням; не змінювати docs у реалізаційному патчі.
- Мінімальні тематичні перевірки: LR2-T19, LR2-T20. Existing future_test_id: TC-AC-08.2-API, TC-AC-08.3-API, TC-AC-08.5-API, MAT-APP-23, MAT-APP-34, MAT-APP-36, MAT-APP-45, MAT-APP-46, STALE-01, CT-03, CLOSED-07, PLACES-01, NT-01, NT-02, AT-05.
- Критерій завершення: All 5 Company transitions with expected_status, own visible row and same internship, stale/terminal denied, no Places cap, Closed does not block; Accepted+history+unique notice same TX, no intermediate commit. A08 not accepted until notice atomicity passes.
- Перед прийняттям: відповідні тести + Ruff виконані, перевірено відсутність несанкціонованих змін, review людиною та Git evidence. NOT RUN.

### M13 — Accepted Notification read/mark-read + Dashboard final

**Група:** SIM-S06. **FR primary:** FR-23. **Cross/support:** FR-13, FR-15, FR-27.
- US: US-08.
- AC: AC-08.8, LR1-AC-12.
- BR/GR: BR-06, BR-07, BR-08, GR-04.
- Технічні рішення LR1: LR1-D-16, LR1-D-40, LR1-D-52, LR1-D-58, LR1-D-65, LR1-D-70, LR1-D-72, LR1-D-73, LR1-D-80, LR1-D-84, LR1-D-86, LR1-D-88.
- API: API-24, API-25.
- Сутності: Accepted Notification, Application, Student Profile, Internship, Company.
- Залежності: M10 dashboard base, M12 atomic notification write path.
- Дозволені модулі/тести (гранична множина): `app/api/notifications.py`, `app/api/schemas.py`, `app/services/notifications.py`, `app/data/notifications.py`, `app/data/applications.py`, `tests/api/test_notifications.py`, `tests/repository/test_notification_persistence.py`. Файли спільної схеми/конфігурації лише за явним планом та погодженням; не змінювати docs у реалізаційному патчі.
- Мінімальні тематичні перевірки: LR2-T20. Existing future_test_id: TC-AC-08.8-API, NT-01, NT-02, NT-03, NT-04, NT-05, NT-06, NT-07, REC-MR.
- Критерій завершення: Unread count/latest deterministic, own mark-read idempotent and explicit, read-only GET, foreign/role checks; restart and dashboard response; notification creation not duplicated here.
- Перед прийняттям: відповідні тести + Ruff виконані, перевірено відсутність несанкціонованих змін, review людиною та Git evidence. NOT RUN.

### M14 — Наскрізні guards, recovery, maintenance, regression

**Група:** CROSS. **FR primary:** —. **Cross/support:** FR-01, FR-02, FR-03, FR-04, FR-05, FR-06, FR-07, FR-08, FR-09, FR-10, FR-11, FR-12, FR-13, FR-14, FR-15, FR-16, FR-17, FR-18, FR-19, FR-20, FR-21, FR-22, FR-23, FR-27.
- US: US-05, US-07, US-08, US-10.
- AC: AC-05.1, AC-05.5, AC-05.6, AC-07.1, AC-07.12, AC-07.9, AC-08.3, AC-08.8, AC-10.1, AC-10.3, AC-10.5, LR1-AC-01, LR1-AC-02, LR1-AC-14.
- BR/GR: BR-01, BR-02, BR-03, BR-04, BR-05, BR-06, BR-07, BR-08, GR-01, GR-02, GR-03, GR-04, GR-05, GR-06, GR-07, GR-08.
- Технічні рішення LR1: LR1-D-17, LR1-D-22, LR1-D-24, LR1-D-25, LR1-D-26, LR1-D-29, LR1-D-30, LR1-D-37, LR1-D-43, LR1-D-45, LR1-D-65, LR1-D-67, LR1-D-68, LR1-D-69, LR1-D-70, LR1-D-71, LR1-D-72, LR1-D-73, LR1-D-74, LR1-D-75, LR1-D-76, LR1-D-78, LR1-D-79, LR1-D-80, LR1-D-81, LR1-D-82, LR1-D-83, LR1-D-84, LR1-D-85, LR1-D-86, LR1-D-87, LR1-D-88.
- API: API-01; all core checked for regression (not additional routes).
- Сутності: All 9 entities, no new business table.
- Залежності: G2 health first; technical invariants implemented incrementally M01–13; final closure after M13.
- Дозволені модулі/тести (гранична множина): `app/config.py`, `app/clock.py`, `app/data/db.py`, `app/data/uow.py`, `app/data/backup.py`, `app/cli.py`, `app/api/errors.py`, `tests/repository/`, `tests/concurrency/`, `tests/performance/`, `tests/api/ (only scoped patches)`. Файли спільної схеми/конфігурації лише за явним планом та погодженням; не змінювати docs у реалізаційному патчі.
- Мінімальні тематичні перевірки: LR2-T01, LR2-T04, LR2-T13, LR2-T16, LR2-T17, LR2-T18, LR2-T19, LR2-T20. Existing future_test_id: HL-01, SQLITE-PREFLIGHT, ISO-01, SECRET-01, CORE-NO-LLM, FK-01, BACKUP-01, RESTORE-01, RBAC-ALL, ERR-01, REC-SG, REC-LI, REC-LO, REC-CA, REC-SU, REC-TR, REC-CI, REC-IT, REC-PA, REC-MR, CLK-01, CLK-02, AUDIT-01, SESSION-RETENTION, CT-05, CT-06.
- Критерій завершення: Not a new product slice: foundational invariants already in relevant writes; final regression, all routes, backup/restore/CLI maintenance, unknown commit, safety, baseline evidence. Full 74 matrix/expanded race/perf/fault suite LR3, no deferral of normative implementation.
- Перед прийняттям: відповідні тести + Ruff виконані, перевірено відсутність несанкціонованих змін, review людиною та Git evidence. NOT RUN.

## 5. Матриця покриття core FR, API та приймання

**Перевірено програмно:** 24 унікальні primary FR в M01–13, API-01–25 у карті, API-26 виключена; 83 core AC (69 base, 14 supplemental) у нормативній карті. Зв’язки §3 та §4.1 порівняно на рівні базових FR↔AC пар. Додаткові LR1-AC з §4.2 враховано явно. 20 T-пакетів посилаються на наявні future_test_id; їхній об’єднаний FR/API coverage = 24/24 та 25/25 (включно health). Це планове покриття ID, не доказ execution або всіх UI/AC.

| FR | Primary M / група | US | AC (base + LR1-AC) | API за §9 + прямі §4; CLI окремо | LR2-T thematic mapping |
|---|---|---|---|---|---|
| FR-01 Самореєстрація | M01 / SIM-S01 | US-10 | AC-10.1, AC-10.2, AC-10.4, LR1-AC-01, LR1-AC-02, LR1-AC-04 | API-01, API-02 | T02, T03, T04, T05, T20 |
| FR-02 Вхід і сесія | M02 / SIM-S01 | US-10 | AC-10.3, AC-10.4, LR1-AC-02, LR1-AC-03 | API-03, API-04 | T02, T03, T04, T12 |
| FR-03 Рольовий доступ і вихід | M02 / SIM-S01 | US-07, US-10 | AC-10.3, AC-10.4, AC-10.5, LR1-AC-03, LR1-AC-14 | API-02, API-03, API-04 | T04, T06, T10, T12 |
| FR-04 Адміністративне створення акаунтів | M02 / SIM-S01 | US-10 | AC-10.2, LR1-AC-04 | —; CLI | T03, T05 |
| FR-05 Профіль студента | M03 / SIM-S02 | US-01, US-07 | AC-01.1, AC-01.2, AC-01.3, AC-01.4, AC-01.5, AC-01.6, LR1-AC-05, LR1-AC-14 | API-05, API-06 | T02, T06, T10, T19 |
| FR-06 Каталог Published | M06 / SIM-S04 | US-02 | AC-02.1, AC-02.2, AC-02.3, AC-02.4, AC-02.5, AC-02.6, AC-02.7 | API-07 | T07 |
| FR-07 Пошук і фільтри | M07 / SIM-S04 | US-03 | AC-03.1, AC-03.2, AC-03.3, AC-03.4, AC-03.5, AC-03.6, LR1-AC-06 | API-07 | T08 |
| FR-08 Деталі практики | M06 / SIM-S04 | US-04 | AC-04.1, AC-04.4, AC-04.5 | API-08 | T07, T09, T11, T13 |
| FR-09 Доступність Apply | M08 / SIM-S05 | US-04 | AC-04.2, AC-04.3, AC-04.4 | API-08, API-09 | T04, T07, T09, T13, T16 |
| FR-10 Створення заявки | M08 / SIM-S05 | US-05 | AC-05.1, AC-05.2, AC-05.7, AC-05.8, LR1-AC-07 | API-09 | T06, T10, T14, T16, T18 |
| FR-11 Унікальність і повторна подача | M08 / SIM-S05 | US-05, US-06 | AC-05.3, AC-05.4, LR1-AC-13 | API-09, API-10 | T01, T15, T16, T17, T18, T19 |
| FR-12 Відновлення та Submit чернетки | M09 / SIM-S05 | US-05, US-06 | AC-05.5, AC-05.6, AC-05.7, AC-05.8, AC-06.2, AC-06.5, LR1-AC-07 | API-11, API-12, API-13 | T04, T06, T09, T10, T13, T14, T16, T17, T18 |
| FR-13 Власні заявки та Dashboard | M10 / SIM-S05 | US-06 | AC-06.1, AC-06.5, AC-06.6, AC-06.7, AC-06.9 | API-10, API-11, API-24 | T16, T18 |
| FR-14 Відкликання | M09 / SIM-S05 | US-06 | AC-06.2, AC-06.3, AC-06.4, LR1-AC-13 | API-13 | T01, T15, T16, T17, T18, T19 |
| FR-15 Деталі та історія заявки | M10 / SIM-S05 | US-06 | AC-06.7, AC-06.8 | API-11 | T16, T17, T18, T20 |
| FR-16 Створення та редагування Internship | M04 / SIM-S03 | US-07 | AC-07.1, AC-07.15, AC-07.2, AC-07.7, LR1-AC-09, LR1-AC-14 | API-15, API-16, API-17 | T06, T07, T09, T10, T11, T14, T16, T18, T20 |
| FR-17 Передача на модерацію | M05 / SIM-S03 | US-07 | AC-07.3, AC-07.7, AC-07.8, LR1-AC-08, LR1-AC-09 | API-18 | T06, T07, T09, T10, T11, T16 |
| FR-18 Керування власними практиками | M04 / SIM-S03 | US-07 | AC-07.10, AC-07.13 | API-14, API-15, API-16 | T10, T12 |
| FR-19 Черга та модерація | M05 / SIM-S03 | US-07 | AC-07.11, AC-07.12, AC-07.13, AC-07.14, AC-07.4, AC-07.5, LR1-AC-08 | API-19, API-20, API-21 | T04, T10, T11, T12, T19 |
| FR-20 Закриття практики | M05 / SIM-S03 | US-04, US-05, US-07, US-08 | AC-04.4, AC-05.5, AC-05.6, AC-07.6, AC-07.9, AC-08.5 | API-07, API-08, API-09, API-11, API-12, API-13, API-18, API-23 | T07, T09, T13, T16, T17, T19 |
| FR-21 Список кандидатів | M11 / SIM-S06 | US-08 | AC-08.1, AC-08.4, AC-08.6, AC-08.7, LR1-AC-10, LR1-AC-11 | API-22 | T04, T12, T19 |
| FR-22 Відбір кандидатів | M12 / SIM-S06 | US-06, US-08 | AC-08.2, AC-08.3, AC-08.5, LR1-AC-10, LR1-AC-13 | API-23 | T13, T15, T16, T17, T18, T19, T20 |
| FR-23 Accepted-повідомлення | M13 / SIM-S06 | US-08 | AC-08.8, LR1-AC-12 | API-23, API-24, API-25 | T16, T17, T19, T20 |
| FR-27 Журнал життєвих циклів | M10 / SIM-S05 | US-05, US-06, US-07, US-08 | AC-05.1, AC-05.2, AC-06.8, AC-07.1, AC-07.4, AC-07.5, AC-08.2, AC-08.3, LR1-AC-07, LR1-AC-12, LR1-AC-13 | API-09, API-11, API-13, API-15, API-18, API-21, API-23 | T01, T06, T10, T12, T14, T15, T16, T17, T18, T19, T20 |

FR-03 server RBAC — transversal all protected API; FR-20 and FR-27 shared across multiple writers, including M04/05/08/09/12/13. FR-04 primary CLI: API-02 only public staff denial, not a provisioning endpoint. Base AC with UI-only components stay UI; API evidence cannot close their visual/navigation requirements.

### 5.1 API ownership / completion

| API | Method/path | Підзрізи | Final gate |
|---|---|---|---|
| API-01 | GET `/health` | M14 | G2 initial; M14 final |
| API-02 | POST `/api/v1/auth/signup` | M01 | M01 |
| API-03 | POST `/api/v1/auth/login` | M02 | M02 |
| API-04 | POST `/api/v1/auth/logout` | M02 | M02 |
| API-05 | GET `/api/v1/students/me/profile` | M03 | M03 |
| API-06 | PATCH `/api/v1/students/me/profile` | M03 | M03 |
| API-07 | GET `/api/v1/internships` | M06, M07 | M07 |
| API-08 | GET `/api/v1/internships/{internship_id}` | M06 | M06 |
| API-09 | POST `/api/v1/internships/{internship_id}/applications` | M08 | M08 |
| API-10 | GET `/api/v1/students/me/applications` | M10 | M10 |
| API-11 | GET `/api/v1/students/me/applications/{reference}` | M09, M10 | M10 |
| API-12 | POST `/api/v1/students/me/applications/{reference}/save-draft` | M09 | M09 |
| API-13 | POST `/api/v1/students/me/applications/{reference}/status-commands` | M09 | M09 after all A01–04 |
| API-14 | GET `/api/v1/companies/me/internships` | M04 | M04 |
| API-15 | POST `/api/v1/companies/me/internships` | M04 | M04 |
| API-16 | GET `/api/v1/companies/me/internships/{internship_id}` | M04 | M04 |
| API-17 | PATCH `/api/v1/companies/me/internships/{internship_id}` | M04 | M04 |
| API-18 | POST `/api/v1/companies/me/internships/{internship_id}/commands` | M05 | M05 |
| API-19 | GET `/api/v1/moderation/internships` | M05 | M05 |
| API-20 | GET `/api/v1/moderation/internships/{internship_id}` | M05 | M05 |
| API-21 | POST `/api/v1/moderation/internships/{internship_id}/commands` | M05 | M05 |
| API-22 | GET `/api/v1/companies/me/internships/{internship_id}/candidates` | M11 | M11 |
| API-23 | POST `/api/v1/companies/me/internships/{internship_id}/candidates/{reference}/status-commands` | M12 | M12 |
| API-24 | GET `/api/v1/students/me/dashboard` | M10, M13 | M13 |
| API-25 | POST `/api/v1/students/me/notifications/{notification_id}/mark-read` | M13 | M13 |
| API-26 | POST `/api/v1/students/me/ai/recommendations` | — | ЛР4 DEFERRED |

### 5.2 Двадцять тематичних приймальних сценаріїв (NOT RUN)

Таблиця не замінює 370-рядковий CSV і не додає нових нормативних expected_result. Тема — набір прикладів/параметрів із чинних тестових намірів. Перші/мінімальні перевірки ЛР2 мають бути фактично запущені; розширені випадки LR3 не позначати PASS на підставі representative subset. Якщо перевірено лише частину існуючого future ID, зберегти execution_status NOT RUN або явний partial evidence без повного PASS.

| LR2 ID | Сценарій | Існуючі future_test_id | Критерії |
|---|---|---|---|
| LR2-T01 | Каркас, ізоляція, SQLite та технічна відтворюваність | HL-01, SQLITE-PREFLIGHT, ISO-01, FK-01, SECRET-01, CORE-NO-LLM, BACKUP-01, RESTORE-01 | GET /health 200; повторна ініціалізація без дублювання/стирання; ізольована DB; FK/UNIQUE; restart того самого файла; preflight; мінімальний backup/restore з анулюванням відновлених сесій. Негативні: несправна DB/невідповідні можливості не приймаються, тестова база не є робочою. Повна ротація 8 запусків/benchmark — ЛР3. |
| LR2-T02 | Student Signup, цілісність і межі | TC-AC-10.1-API, DT-01, DT-03, SG-02 | 201 Account+Profile+Session, token лише після commit, профіль з null/[]; пароль на межах 15/128 проти 14/129; штучний збій Profile/Session — підтверджений rollback. |
| LR2-T03 | Company Signup та глобальна унікальність | TC-AC-10.2-API, DT-02, DT-04, CLI-PUBLIC-DENY, CT-06 | 201 Account+Company+Session, name required лише Company, однакові назви різних Company допустимі; 422 staff/невірна форма; normalized duplicate 409, race дає один committed account. |
| LR2-T04 | Login, Logout, session та RBAC | TC-AC-10.3-API, TC-AC-10.4-API, TC-AC-10.5-API, AUTH-01, AUTH-02, RBAC-ALL, DT-14, CLK-01, SESSION-RETENTION | Валідний Login 200, trusted role, 24h, Logout 204 без body; expired/revoked/invalid 401, wrong role 403, foreign 404; session current only, digest не розкривається. Базова параметризація protected routes; unsafe clock fail closed; retention лише eligible. Розширені transport/clock edges — ЛР3. |
| LR2-T05 | CLI bootstrap та staff provisioning | CLI-01, CLI-02, CLI-PUBLIC-DENY | Один bootstrap, дозволені Moderator/Admin лише authorized CLI; повтор і спроби створити Student/Company відхиляються; admin REST відсутній; секрети не в argv/logs. |
| LR2-T06 | Profile PATCH та privacy | TC-AC-01.1-API, TC-AC-01.2-API, TC-AC-01.3-API, TC-AC-01.4-API, TC-AC-01.5-API, DT-05, DT-06, DT-07, PT-01, PT-02, PT-03, PT-04, PT-05, PT-06, PT-08, PT-09, PT-10, PT-11, PT-12, PT-13, LWW-01, LWW-02 | GET/PATCH own; nullable contacts, [] clear, trim/dedup; required resultant fields; omission no change; empty/unknown/forbidden/mixed invalid 422; 200 no-op timestamps unchanged; 403 wrong role; basic LWW independent keys. |
| LR2-T07 | Published catalogue | TC-AC-02.1-API, TC-AC-02.2-API, TC-AC-02.3-API, TC-AC-02.4-API, TC-AC-02.6-API, TC-AC-02.7-API, DT-09, CLOSED-01 | 200 Published only, expired stays visible, stable id ASC, [] for empty; other states excluded; C/M read only, filters forbidden. |
| LR2-T08 | Пошук і точні AND-фільтри | TC-AC-03.1-API, TC-AC-03.2-API, TC-AC-03.3-API, TC-AC-03.4-API, TC-AC-03.5-API, TC-AC-03.6-API, DT-16 | q substring title/description/requirements; direction/technology trim+casefold exact; company_id/work_format exact; AND, [], unknown/repeated/invalid filters 422, student-only key for C/M 403; integration after experiment. |
| LR2-T09 | Деталі Internship та Apply eligibility | TC-AC-04.1-API, TC-AC-04.2-API, TC-AC-04.3-API, TC-AC-04.4-API, TC-AC-04.5-API, DT-10, CLOSED-02, DT-15 | Published/Closed direct detail 200; Student can_apply+reason, C/M both absent; hidden states 404; priority Closed>expired>Accepted>active; read reason enum vs write error code per API §3/4 (see clarification TC-LR2-01). |
| LR2-T10 | Керування Company Internship | TC-AC-07.1-API, TC-AC-07.2-API, TC-AC-07.7-API, TC-AC-07.10-API, TC-AC-07.13-API, DT-08, PT-01, PT-02, PT-04, PT-05, PT-06, PT-07, PT-08, PT-09, PT-10, PT-11, PT-12, PT-13, LWW-03, AT-01 | 201 Draft із permitted incomplete fields; own list/detail; valid PATCH only Draft/Rejected; unknown/system fields 422; foreign 404; invalid state 409; no-op unchanged; initial Internship history exactly 1. |
| LR2-T11 | Send та повторна модерація | TC-AC-07.3-API, TC-AC-07.7-API, TC-AC-07.8-API, PT-14, DT-08, DT-15, MAT-INT-12, MAT-INT-42, MAT-INT-11 | I01/I02: completeness 12 fields, normalized stored diff after Reject, revision increments and history +1; incomplete draft/unchanged/reverted 409; invalid payload 422. |
| LR2-T12 | Moderator queue та approve/reject | TC-AC-07.4-API, TC-AC-07.5-API, TC-AC-07.11-API, TC-AC-07.12-API, TC-AC-07.13-API, TC-AC-07.14-API, MAT-INT-23, MAT-INT-24, DT-13, DT-14, CT-04, MOD-03, MOD-04, PRIV-02 | Pending only; approve/reject valid current revision; comment optional max 500, approve with comment 422; stale/known previous cycle 409, unknown 404; one winner; no candidate data; history/snapshot atomic. |
| LR2-T13 | Close та cross-workflow guards | TC-AC-07.6-API, TC-AC-07.9-API, MAT-INT-35, MAT-INT-51, CLOSED-01, CLOSED-02, CLOSED-03, CLOSED-04, CLOSED-05, CLOSED-06, CLOSED-07, CLOSED-08, CT-05 | I05 closes Published own; no reopen, catalogue hides; detail accessible; create/Submit blocked, Resume/Save unchanged; submitted workflow and allowed withdraw continue; close-vs-submit race. |
| LR2-T14 | Створення Application і initial history | TC-AC-05.1-API, TC-AC-05.2-API, TC-AC-05.8-API, DT-11, AT-01 | 201 new Draft/Submitted, same contextual Student/internship, generated unique ref, submitted_at null/now accordingly, exactly one initial event null→actual; malformed input/closed/foreign denied; no fake Draft→Submitted for direct Submit. |
| LR2-T15 | Duplicate/reapply та race | TC-AC-05.3-API, TC-AC-05.4-API, CT-01, FK-01 | Draft/Submitted/Under Review/Interview/Accepted блокують новий запис; Rejected/Withdrawn дозволяють новий за valid guards; 409 no mutation; дві одночасні create — один blocking pair. |
| LR2-T16 | Resume/Save/Submit Draft | TC-AC-05.5-API, TC-AC-05.6-API, TC-AC-06.2-API, TC-AC-06.5-API, MAT-APP-12, DT-10, PT-12, CT-02, CT-05, AT-03, AT-05, REC-SU, CLOSED-04, CLOSED-05 | M09 A01 success same ID/ref, one submitted_at+history; expected_status stale, closed, expired, foreign/no session/wrong role denied. Resume and save even Closed/expired without mutation, no new fields; fault before commit rollback. Full recovery/fault suite LR3; no false PASS for subset. |
| LR2-T17 | Withdraw, stale та terminal | TC-AC-06.2-API, TC-AC-06.3-API, TC-AC-06.4-API, MAT-APP-27, MAT-APP-37, MAT-APP-47, MAT-APP-11, MAT-APP-15, CT-03, AT-03, CLOSED-06 | A02–04 succeed irrespective of expiry/Closed, same reference; repeat/forbidden/stale 409 or applicable scoped/role error; terminal unchanged; no delete; race vs Accept only one winner. |
| LR2-T18 | Own applications, details, dashboard, audit | TC-AC-06.1-API, TC-AC-06.5-API, TC-AC-06.6-API, TC-AC-06.7-API, TC-AC-06.8-API, TC-AC-06.9-API, AT-01, AT-02, AT-03, AT-04, AUDIT-01, CLK-02 | Own all 7 statuses, deterministic order, [] empty, foreign 404, history sorted changed_at/id, actual UTC + committed ID; GET read-only; no-op/denied no event. Dashboard after notification integration. Restart persisted records. |
| LR2-T19 | Кандидати та Company transitions | TC-AC-08.1-API, TC-AC-08.2-API, TC-AC-08.3-API, TC-AC-08.4-API, TC-AC-08.5-API, TC-AC-08.6-API, TC-AC-08.6, PLACES-01, PRIV-01, PRIV-02, DT-12, MAT-APP-23, MAT-APP-34, MAT-APP-36, MAT-APP-45, MAT-APP-46, STALE-01, CT-03, CLOSED-07 | Own Internship, 7 exact live fields; Draft hidden, Withdrawn separate readonly; foreign/mismatch/Draft 404, Moderator 403; A05–09, stale 409, terminal, no capacity guard; Accepted notification same TX. |
| LR2-T20 | Accepted notification, rollback, persistence | TC-AC-08.8-API, NT-01, NT-02, NT-03, NT-04, NT-05, NT-06, NT-07, AT-05, ERR-01, REC-MR | Accept+history+notification atomic; one unique notice, unread/latest order; GET no mutate, mark-read own once, repeat identical; foreign 404/wrong role 403; restart retains notice and applications; injected failure rollback. End-to-end workflow incl independent rerun pytest/Ruff. |

### 5.3 Точне тлумачення похідного тестового рядка

**TC-LR2-01 — TR-0160 / CLOSED-02 (вирішуване за чинним контрактом, не нове бізнес-правило).** CSV expected_result містить «Closed, can_apply=false, причина APPLY_CLOSED» для GET API-08 200. API §3.2 `$defs.InternshipDetails` однозначно задає read enum `CLOSED`, `DEADLINE_EXPIRED`, `ALREADY_ACCEPTED`, `ACTIVE_APPLICATION`; API-09/13 та §8 задають 409 error codes `APPLY_CLOSED`, `APPLY_EXPIRED`, `APPLY_ACCEPTED`, `APPLY_ACTIVE`. Тому API-08 GET Closed → 200, `can_apply=false`, `apply_block_reason="CLOSED"`. API-09 Create або API-13 Submit Closed → 409, error.code `APPLY_CLOSED`. Для API-11 `submit_block_reason` також read enum, Closed→`CLOSED`. Правило пріоритету LR1-D-57 незмінне. Вихідний CSV expected_result механічно збережено; до прив’язування executable test оформити цю конкретизацію у notes/контрольованій документаційній зміні (не непомітно змінювати normative expected result). Це однозначний пріоритет точного API schema над похідною приміткою (requirements §6.1.12). Не блокує вибір baseline; reviewer має бачити цей запис до M06.

Методичка §5: усі тести ізольовані `tmp_path` file DB через app factory, TestClient без мережевого сервера; власний незалежний запуск pytest і Ruff перед фінальним тегом. Повна матриця 74, security/transport/fault/races, performance NFR-01 (1000/1000/5000, 10 клієнтів, кожна успішна контрольна операція <1000 ms, не p95 заміна), backup retention 8 cycles, coverage — розширена ЛР3. Нормативні механізми безпеки/backup/clock/unknown commit повинні бути реалізовані вже в ЛР2; якщо runtime доказ ще відсутній, NOT RUN, не PASS.

## 6. Виправлений порядок реалізації та Git quality gates

Наведено план майбутніх дій, без виконання команд або commits у LR2-INT-02.

| Gate | Вхід та робота | Вихід / критерій переходу | Git |
|---|---|---|---|
| G0 — baseline | lab01-spec, повні canonical docs, repaired CSV, план | Звірка VERIFIED, team decisions APPROVED. Окремий human review, teacher §Б.5 approval до G1 tag | документаційний commit після ручного перегляду; lab01-spec не пересувати |
| G1 — Skill v0 | Погоджені зрізи, канонічні docs; сформувати SKILL.md ≤100 рядків, description ≤1024, refs; 4–6 selection probes у нових сесіях (≥2 positive, ≥2 negative); реальні результати, уточнити description | Фактичний Codex selection evidence або явно documented fallback; Skill v0 review | окремий commit/tag `lab02-skill-v0` до першого implementation commit |
| G2 — каркас | Python 3.14 (LR2-D-01), venv, сумісні фактичні залежності, lock; runtime SQLite >=3.38, JSON/generated columns/FK/partial unique/safe WAL or DELETE fallback, health, isolated tmp_path app factory, no production data | Старт health, ідемпотентна schema init, preflight фактично пройдені; немає business implementation до Skill tag | перший implementation commit після lab02-skill-v0 |
| G3 — identity/profile | M01→M02→M03; shared UoW/auth/clock, CLI and profile | T02–06 representative cases, auth/role/atomic Signup, reviewed | малі commits по підзрізах |
| G4 — practices & catalogue | M04→M05→M06; own draft/moderation/close, read model | T07/09–13 із доступними залежностями; cross guards final M14 | reviewed commits |
| G5 — experiment during M07 | Freeze 2 exact predicates common contract/tests before implementation; actual random allocation, parallel branches; record first/final results then integrate AND | docs/experiment-lr2.csv, real evidence; T08 | experiment baseline + distinct first/final commits; integration commit |
| G6 — Application create | M08, common UoW/history/guards and schema of API-13 fixed; do not implement A01 beforehand | T14–15 + relevant guards, tests green; ready for bounded A01 | M08 accepted commit |
| G7 — controlled AI draft within M09 | Codex with Skill v0, relevant §6/API-13/T cases; narrow A01 patch, self-review then only pytest/Ruff, max 2 fix attempts | Actual first meaningful AI-draft saved before human review; human acceptance or necessary fixes; Skill v1 with at least one fact-based improvement | `lab02-ai-draft` or preserved patch; human review/fix commit; separate Skill v0→v1 commit |
| G8 — remaining M09–M10 | Resume/Save, A02–04, own read/history/dashboard base; verify A01 after integration | T16–18; no pretend complete API-24 before M13 | small reviewed commits |
| G9 — M11→M12→M13 | Candidate privacy, all Company transitions, Accept atomic notice inside M12; read/mark in M13 | T19–20; API-24 final, all 24 core routes plus health | small reviewed commits |
| G10 — M14 final integration/maintenance | All core, technical recovery/backup/RBAC/clock, restart, clean install, independent pytest/Ruff, actual evidence, trace updates; no AI provider needed | All required core code accepted; 20 thematic scenario outcomes honest, known defects list; report 2–4 pp; team review and demo | final accepted commit, tag `lab02-implemented` only after green/reproducible version |

**Ordering correction:** AI-draft is part of M09/G7, after M08 and before M09 remaining work; not after entire core. Experiment is part of M07/G5 before integration of its two predicates; not after final backend. No re-tagging or falsified history.

## 7. Contract for the bounded Codex AI-draft (M09 / A01)

Source: requirements §6.2.2 A01, §6.3, §6.7, §6.8, §6.9/6.11; D-39/43/57/62/65/68/72/74/80/82/87; API-13 §4, `$defs.StudentApplicationStatusCommand`, §5/8; trace IDs MAT-APP-12, TC-AC-05.5-API, TC-AC-05.6-API, DT-10, CT-02, CT-05, CLOSED-04, AT-05, REC-SU. User request via authorized Student, exact body expected_status=Draft, target_status=Submitted, canonical reference, same identity. Re-read state inside write transaction; check own Draft, expected_status current, Published, inclusive Kyiv deadline, no other blocking pair. Successful 200 same ref and ID, submitted_at once, updated_at actual UTC, one Draft→Submitted event, role Student; no notification. No new row. Repeated/stale/guard violation 409 as applicable, malformed 422, role/auth/ownership 401/403/404 per contract. Known before-commit failure rollback; uncertain write commit 500 COMMIT_OUTCOME_UNKNOWN, recovery read and no blind retry. Source constraints prevail.

Precondition: M08 accepted with common UoW, reference lookup, canonical clock, eligibility read helper and history insertion primitives already available. Prepare request schema/interface from existing API without implementing A01 in advance. Do not instruct Codex to produce other status commands or generalized framework. Candidate 5-file allowlist: `app/api/applications.py`, `app/services/applications.py`, `app/data/applications.py`, `tests/api/test_application_status.py`, `tests/repository/test_application_tx.py`. Shared schema/history already available; if actual files differ, amend exact allowlist with a human before asking Codex. No arbitrary changes to docs, dependencies, other slices or tests to force pass. No code generated at this stage.

1. Human selects clean working branch from accepted M08, confirms exact allowed paths, gives Skill v0 and relevant source sections only.
2. Codex reports slice, context, planned checks, 3–5 step plan; human confirms before edits.
3. Codex makes bounded A01 diff only; inspect diff for network/process/file/delete risks, SQL and fixture isolation.
4. Agent may run only `python -m pytest -q` and `python -m ruff check app tests --select E4,E7,E9,F,I` after safety check. At most two automatic fixes/rechecks; stop on persistent failure and report.
5. Save first meaningful AI version after its own allowed fixes before human changes: commit/tag `lab02-ai-draft` or patch + base hash. Preserve failures, actual outputs, tool/model and prompt.
6. Independent human reviews implementation and tests (not AI reviewing itself). Check authorization precedence, stale state, Kyiv boundary, conditional update, same ID and atomic history, duplicate protection and actual DB before/after.
7. Accept without edits if truly justified by tests; otherwise record actual modifications/rejections and retest. Never invent a defect.
8. Derive at least one real Skill v1 improvement from observed usage; explanation and separate commit. If no code fix was needed, still record a genuine clarity/evidence improvement based on actual use, not fabricated defect.
9. Continue remaining M09 then M10–13.

## 8. AI/no-AI microexperiment — approved design, actual execution NOT RUN

The priority candidate direction/work_format was examined against API §3.1 CatalogueQuery: direction requires trim/casefold exact match, work_format is exact enum Remote/Office (case-sensitive, invalid string rejected). The two have different boundary normalization. To ensure comparable pure functions, recommend **company_id and work_format**. Both are exact scalar filters on already validated/typed values. company_id is positive int64; work_format is the exact Remote/Office enum. No normalization rule is changed; direction and technology remain as specified in the rest of M07.

**Common contract (not implementation):** one task checks exact company_id, the other exact work_format, against a read-only Internship record projection. An omitted filter represented internally by None means no restriction (true regardless of field value). Present, valid filter means exact equality of the corresponding typed value, no substring, no casefold of work_format, no conversion of strings/numbers, no DB/network/IO, no mutation. If corresponding persisted nullable value absent and filter present, no match. Company ID on valid persisted Internship is non-null; null handling for company_id is not a new business input and should not be used to fabricate invalid persisted records. Validation of invalid present query parameters occurs upstream per API (§3.1/5), not inside these predicates; None is omission, not acceptance of `?company_id=null`. No new user-visible API.

| Identical categories | Task A — company_id | Task B — work_format |
|---|---|---|
| Filter omitted (None) | matches valid record | matches valid record |
| Exact equal validated value | matches | matches |
| Exact unequal validated value | no match | no match |
| Repeated evaluation / unchanged input | deterministic, no mutation | deterministic, no mutation |
| Boundary outside predicate | invalid int/query rejected by API | invalid enum/query rejected by API |

No preassigned AI/no-AI allocation. Two students drawn by lot at actual experiment, start simultaneously from same agreed contract and comparable fixture/test set; no access to other implementation until both first/final snapshots. Other participants prepare neutral tests and observe actual time; no assigned names now. No AI for no-AI task, no generated answer for either branch in this document. AI branch uses actual Codex tool/model, record Skill active yes/no or N/A if unavailable. If Skill active, describe branch AI+Skill. Freeze test contract before start. Separate experimental branches/base, preserve first result before human content edits, final result after checks; integrate both only after experiment, then validate AND with q/direction/technology and Published scope. If common helper refactor desired, do it only after snapshots and review.

Metrics: total elapsed wall-clock from receiving contract to verified acceptable solution (includes prompt, wait, reading, integration, manual changes, tests; distinguish post-experiment combined integration time if shared), first test passed/failed counts, final tests, actual meaningful edits + reasons, AI calls, automatic re-runs, tool/model, Skill activation, quota if exposed else N/A, participant, contract/base and first/final commit hashes, limitations. `docs/experiment-lr2.csv` future schema: task_id, field, executor, mode, tool_model, skill_active, base_commit, first_commit, final_commit, start_time, first_time, end_time, total_seconds, first_passed, first_failed, final_passed, final_failed, meaningful_edits, edit_reasons, ai_requests, agent_test_reruns, quota, evidence, limitations. No rows now; no fabricated result. One observation cannot prove causal or statistical superiority; participants, field type and experience may differ. Source: method §4 p.5.

## 9. Codex workflow (future, environment not yet verified)

1. Open existing repository in authorized Codex environment, confirm correct repository and worktree/branch, clean status and base hash; read only initially. Verify local `main` and tag match expected baseline or review actual differences. Do not overwrite another participant’s changes.
2. Human places reviewed canonical docs/ into repo; keep `lb1/`, preserve lab01-spec. Git doc commit; no code before Skill tag.
3. After instructor approval, prepare `.agents/skills/internship-slice/SKILL.md` + `references/slices.md` in next interaction, not now. Verify discovery in actual Codex UI/session; test 4–6 fresh prompts. If environment does not recognize Skill, do not claim it did: check configuration or use manually provided Skill as §2 allows; record limitation.
4. Freeze Skill v0 commit/tag before implementation. Environment setup by humans with actual Python 3.14 (3.14.5 verified on one participant’s computer, LR2-D-01), clean venv, pinned real dependencies. Do not guess lock versions. Include argon2-cffi, email-validator, tzdata when needed, httpx/TestClient per architecture; pytest/Ruff verified actual runtime. SQLite preflight in actual Codex/student environment, not this sandbox.
5. One requested sub-slice at a time; agent reads named docs sections, proposes plan and exact allowlist, waits for human approval, changes only required files. Inspect diff before running allowed checks. No arbitrary shell/network/delete, no secrets.
6. Capture `git diff`/base commit, actual command stdout/stderr, exit codes, test counts, failing cases and accepted/rejected decisions. Agent may run only pytest/Ruff specified in Skill, not git mutations or dependency installs; human controls commits/tags.
7. Human runs checks independently; review other participant’s patch, sign off with actual review evidence, then commit. No invented reviewer names/time or quotas. Keep initial AI draft and separate v1 improvement.
8. Final clean install from lock + README; restart persisted synthetic DB; end-to-end demonstration Student/Company/Moderator, CLI, Catalog AND, submit/withdraw/accept, history and notification. Full core independent of LLM. Preserve lab02-implemented as LR3 starting point; known defects list, future UI and AI deferred.

## 10. Artifacts and evidence required by method

Method §6–7 p.7–8: actual working app/tests, Skill v0/v1, README and lock, docs/lab-02.md 2–4 pages, docs/experiment-lr2.csv, continued ai-log, actual test references in traceability, Git hashes/tags, first AI draft and final. `python -m pytest -q` and `python -m ruff check app tests --select E4,E7,E9,F,I` (same rules across team), actual logs not invented. Program/test contribution and review from each of five participants, roles not allocated in this step. Preserve actual AI context/model/requests, decisions and limits. GitHub public repository must not contain credentials/real personal records or SQLite files. Instructor approval and actual defense evidence pending.

## 11. Instructor approval request (draft; approval OPEN)

Добрий день! Просимо погодити адаптацію ЛР №2 для нашої погодженої теми Student Internship Manager. Плануємо повний core backend (FR-01–23, FR-27, 24 продуктові REST-операції, health, CLI), Python/FastAPI та SQLite, демонстрацію через Swagger UI без заяви про виконання frontend. Виділили шість функціональних груп: реєстрація й доступ; профіль студента; керування практиками й модерація; каталог/пошук; заявки та історія; кандидати, відбір і повідомлення. Для контролю якості — 20 тематичних приймальних сценаріїв, малі підзрізи, Skill internship-slice, контрольований AI-патч Draft→Submitted та мікроексперимент AI/no-AI. Через більший за Mini Issue Tracker scope зберігаємо погоджені FR і розділяємо роботу на невеликі diff; кількість core файлів може перевищувати орієнтир 8–15. ЛР2 — реалізація й базова верифікація, ЛР3 — розширене тестування, ЛР4 — AI-рекомендації. Просимо погодити масштаб, зрізи, 20 тематичних сценаріїв, Swagger-only backend демонстрацію і локальний HTTP з синтетичними даними до фіксації lab02-skill-v0 відповідно до додатка Б.

## 12. Залишкові blockers та статус

Нормативна звірка completed, невідновлених CSV полів 0. TC-LR2-01 resolves by explicit API schema; перед тестуванням контрольована конкретизація. Instructor approval OPEN, Skill v0 review/selection NOT RUN, runtime/pytest/Ruff NOT RUN, human review NOT VERIFIED. No GitHub writes, no implementation, no Skill. Next interaction: prepare Skill only after required approvals/review, not automatically.

**BASELINE PREPARED — PENDING INSTRUCTOR APPROVAL AND SKILL V0 REVIEW.**
