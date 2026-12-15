# Student Internship Manager — Architecture

**Шлях:** `docs/architecture.md` · **Редакція:** 0.3 (ЛР1, етап 8)  
**База:** `docs/requirements.md` v0.6, SRS v1.1; LR1-D-01–88; `docs/api-contract.md` v0.2.  
**Статус:** ARCHITECTURE DESIGN v0.3 — HUMAN REVIEW NOT VERIFIED. Усі програмні перевірки NOT RUN.

> **Актуалізація LR2-INT-02 (30.11.2026): HUMAN REVIEW NOT VERIFIED.** Команда не може незалежно підтвердити задеклароване перехресне людське рев’ю ЛР1, його дати, авторство та PASS. Це не є твердженням, що рев’ю не відбулося. GitHub `main` і `lab01-spec` перевірено: обидва вказують на `99b923126dee22e7f3d86cc503da8d196c60b059`. Історичні записи ЛР1 та `lb1/` збережено; поточні статуси визначаються LR2-INT-02. Погодження викладачем масштабу і зрізів ЛР2 — OPEN. Усі програмні перевірки — NOT RUN. Див. [baseline reconciliation](baseline-reconciliation.md) та [план ЛР2](lr2-implementation-plan.md).

## 1. Цілі, межі та джерела

Ціль — реалізувати 27 FR, 10 US, 79 базових + 15 додаткових AC, 7 базових + 4 навчальні NFR без зміни предметної області. Єдине джерело правил — `requirements.md` §2–6, §8; цей документ визначає механізми реалізації та посилається на відповідні розділи. Суперечність вирішується контрольованою зміною requirements, не альтернативним правилом в API. Методичка ЛР1, кроки 4–8, визначає форму контракту, модель, компоненти й два ADR. G1–G4 допомагають визначати UI-сценарії, але не замінюють SRS. Review Log §12 requirements пояснює guards та невирішені ризики. SRS v1.2, вихідні G1–G4 та Figma не змінено.

| Ціль | Архітектурна відповідь | Критерій майбутньої перевірки |
|---|---|---|
| Відповідність FR | §4.5 покриває FR-01–27, правила в Service | Всі 27 мають компонент і тестовий намір |
| Простота і розвиток | Один FastAPI процес, модулі за областю, sqlite3, ADR-001/002 | Локальний запуск без додаткових сервісів; зміна адаптера без зміни ядра |
| Тестованість | Ін’єкція UoW, clock, AI adapter; pytest | Unit + integration з ізольованою DB |
| Контроль доступу | Auth dependency + повторна перевірка Service, scoped queries і whitelist | 401/403/404; рівно 7 кандидатських полів, zero secrets |
| Цілісність | FK RESTRICT, constraints, BEGIN IMMEDIATE, conditional writes, history/notification | TX-01–10, rollback та races, 74 клітинки матриць |
| Незалежність від AI | AI adapter лише через Service, без write repository | ЛР2–3 без LLM; у ЛР4 stub і failure 503 без мутацій |
| Продуктивність | Короткі TX, вимірювання, індекси; бюджет lock | NFR-01: кожна успішна контрольна операція <1000 мс |
| Відтворюваність | Зафіксовані версії, перевірка runtime SQLite, timezone data, README | Чисте середовище, synthetic fixtures, без secrets у Git |

**Фази:** ЛР1 — проєктування всього scope; ЛР2 — основний backend (9 US, 69 базових + 14 додаткових AC), ЛР3 — його тестування, ЛР4 — FR-24–26/US-09 (10 базових + 1 додатковий AC). UI-вимоги не видаляються; Swagger демонструє API, не підтверджує повноцінний frontend, responsive/accessibility чи прототип. Технічний адміністратор не четверта продуктова роль. Додаткове погодження викладача щодо масштабу, UI й localhost HTTP не підтверджено. Немає Redis/Celery, брокера, Docker/Kubernetes, мікросервісів, cloud, vector DB, password reset/OAuth/MFA/refresh tokens. Збережено advisory-only AI, без AI-автоподачі/відбору. Немає бізнес-Delete, notification center або верифікації роботодавців.

### 1.1. Стек та статуси

Python (цільова гілка 3.14 за LR2-D-01, локально перевірено 3.14.5 на комп’ютері учасника, сумісність залежностей NOT VERIFIED), FastAPI, Pydantic v2, стандартний `sqlite3`, pytest, Git/GitHub, Swagger UI. ASGI runner Uvicorn, `argon2-cffi`, `email-validator` (без DNS), `tzdata` якщо OS не надає IANA zoneinfo (зокрема Windows), HTTP test client для pytest — мінімально обґрунтовані залежності. Версії сумісного набору зафіксувати в ЛР2; не заявляти, що встановлено. Рішення APPROVED — явне погодження або делеговане технічне рішення в межах запиту; DESIGN — обґрунтований проєктний механізм/початковий параметр, ще не виміряний; PROPOSED — потребує погодження; DEFERRED — пізніша фаза. Всі design-параметри можуть бути переглянуті через журнал, без послаблення NFR.

## 2. System Context Diagram

```mermaid
flowchart LR
    ST[Student]
    CO[Company Representative]
    MO[Moderator]
    AD[System Administrator]
    subgraph CLIENT[Недовірене клієнтське середовище]
        UI[Browser / Swagger UI / REST client]
    end
    subgraph HOST[Довірений серверний хост]
        BE[FastAPI backend]
        CL[Захищений локальний CLI]
        DB[(SQLite DB)]
        BK[Backup command]
        FS[(Protected backup directory)]
        AI[AI Adapter - ЛР4]
    end
    LLM[Зовнішній AI provider - ЛР4]
    ST --> UI
    CO --> UI
    MO --> UI
    UI -->|HTTPS / локальний умовний HTTP| BE
    BE -->|Дозволені проєкції| UI
    AD -->|Локальний OS доступ + пароль| CL
    CL -->|Спільні сервіси, не HTTP| BE
    BE -->|Через Data Layer| DB
    BK -->|SQLite Backup API| DB
    BK --> FS
    BE -->|Через Service| AI
    AI -->|Мінімальний masked payload| LLM
    LLM -->|Недовірена відповідь| AI
```

Стрілка CLI → backend означає виклик спільних сервісів у процесі CLI, не HTTP і не публічний admin endpoint. Backup command — технічний процес, не роль у UI. Межа браузер/сервер: довіряти лише перевіреній сесії та серверному role/ownership; client ID/expected_status/review_revision є параметрами, а не повноваженнями. HTTPS у deployment; HTTP localhost лише синтетична навчальна демонстрація за умовним D-24. SQLite файл, WAL/SHM, backup, секрети конфігурації — поза web root, доступ лише довіреному OS account. AI provider зовнішній, його payload мінімізовано, відповідь не має права виконувати команди або визначати відбір. System Administrator не може переглядати заявки/кандидатів через продукт; host administrator технічно має доступ до файлу, тому OS ACL і обмежені облікові записи критичні.

## 3. Component Diagram та правила залежностей

```mermaid
flowchart TD
    C[REST client] --> R[API routers and schemas]
    C --> A[Authentication dependencies]
    R --> A
    subgraph API[API Layer]
        R
        A
        E[HTTP error mapping]
    end
    subgraph SVC[Service Layer]
        AUTH[Auth / RBAC policy]
        P[Profile service]
        I[Internship and catalogue service]
        AP[Application and candidate service]
        N[Notification and audit service]
        REC[Recommendation service - LR4]
        DOM[Domain enums / exceptions / clock port]
    end
    subgraph DATA[Data Layer]
        U[Unit of Work / transaction manager]
        REP[Repositories and scoped read models]
        CN[Connection factory]
        B[Backup mechanism]
        DB[(SQLite)]
    end
    CLI[CLI] --> AUTH
    BC[Backup command] --> B
    A --> AUTH
    R --> P
    R --> I
    R --> AP
    R --> N
    R --> REC
    R --> AUTH
    R --> E
    AUTH --> DOM
    P --> DOM
    I --> DOM
    AP --> DOM
    N --> DOM
    REC --> DOM
    AUTH --> U
    P --> U
    I --> U
    AP --> U
    N --> U
    REC --> U
    U --> REP
    U --> CN
    REP --> CN
    CN --> DB
    B --> CN
    REC --> ADP[AI Adapter - LR4]
    ADP --> EX[External LLM]
```

Стрілки — напрям виклику/залежності, не зворотне повернення результату. Service може користуватися спільними domain policy helpers; не створювати взаємні виклики між сервісами. Application service координує history і notification в одному UoW через repositories, а не викликає Notification service з окремою TX. Data Layer повертає typed record/read projection та технічні помилки; не визначає роль або дозволені переходи, хоча WHERE обмежує запит за scoped context, а CHECK/UNIQUE захищають цілісність. Domain — спільні enum, exceptions, DTO/типи та clock port без залежності від FastAPI/SQLite. API робить транспортну валідацію, викликає Service і перетворює domain errors у HTTP відповідно до requirements §6.8; Service не імпортує Request/Response/Pydantic transport schemas. Data Layer не імпортує Service/API. Composition root створює залежності; не прокидати глобальне з’єднання. AI adapter приймає очищений DTO, повертає лише дані, не має DB, UoW, auth token, mutation tools або посилань на Application service. Recommendation service читає дозволені проєкції через read-only UoW і закриває його до зовнішнього запиту.

### 3.1. Компоненти, межі відповідальності та перевірки

| Компонент | Вхід → вихід / відповідальність | Дозволені залежності | Заборонено | FR / NFR | Майбутня перевірка (NOT RUN) |
|---|---|---|---|---|---|
| API routers + Pydantic schemas | HTTP/path/query/body → typed input; response whitelist; 422 transport validation | Service, auth dependency, error mapper | SQL, переходи, довіра до client role, raw DB rows | FR-01–03,05–27; NFR-02/03/04/06 | API schema, role/error tests, Swagger smoke |
| Auth dependencies | Bearer → AuthContext після service lookup; відсутній/невалідний → 401 | Auth service | Власний SQL, довіряти токену як ролі | FR-02/03; NFR-02/04/06 | expired/revoked/invalid session, role spoof |
| Error mapper | Domain exceptions → safe HTTP status/body; unknown commit D-80, api-contract §8 | domain exceptions | SQL/traceback/секрети в response, будь-який lock як 409 | FR-01–27; NFR-04/05/06 | E-01–20, malformed/precedence api-contract §5, tests NOT RUN |
| Auth / RBAC service + security | credentials/token/role request → account/session result, trusted context; policy check, atomic signup/logout | UoW, user/profile/company/session repos, domain clock, security utilities | HTTP types, bypass role, plaintext persistence, LLM | FR-01–04; NFR-02/04/05/06 | SG-01/02, duplicate race, logout, CLI role boundary |
| Profile service | own context + PATCH → validated profile | UoW, profile repo, domain validators | Редагування чужого профілю, raw candidate profile | FR-05; NFR-04/05/06 | DT-05/06/07, PT-01–14, mixed rollback |
| Internship / catalogue service | context + filters/command → scoped list/detail, moderation transitions | UoW, internship/company/history/application read repos, clock/domain | Самостійний статус поза guard, кандидатські дані Moderator | FR-06–09,16–20; NFR-01/04/05/06/07 | matrix 25, expired/Closed, CT-07/08, snapshot, search |
| Application / candidate service | context + reference/command → own application or 7-field candidate row, transition | UoW, application/internship/profile/company/history/notification repos, clock/domain | Універсальний Application PATCH, extra candidate fields, AI decisions | FR-09–15,21/22/23/27; NFR-01/04/05/06/07 | 49 matrix, race, ownership, expected_status, rollback |
| Notification / audit read service | own application/notification selector → read-only history, unread count, latest, explicit mark read | UoW, history/application/notification repos | GET side effect, new notification types, moderator candidate access | FR-13/15/23/27; NFR-04/05/06/07 | NT-01–07, AT-01–05, clock tests |
| Recommendation service (ЛР4) | Student context, text → allowed DTO, validated results or safe failure | UoW read-only, profile/catalogue repo, AI Adapter | Mutation of status/data, secret fields, trust arbitrary LLM output | FR-24–26; NFR-06, LR1-NFR-04 | AI-P01/02, stub success/empty/fail, no DB write |
| Domain & clock | enum, validation, policies, exceptions, clock → typed values/guards | standard Python; no infrastructure imports | FastAPI response, DB SQL, fabricated times | FR-01–27; NFR-01/02/04/05/07 | pure unit tests, controllable clock |
| Repositories | scoped lookup/typed records, parameterized SQL, conditional update count | shared connection provided by UoW, domain types | Own commit, choosing transitions, raw client filters interpolated | FR-01–23/27; FR-24–26 read only; NFR-01/04/05/06/07 | FK/unique, projection, rowcount, JSON fixtures |
| Connection factory / UoW | operation scope → connection/transaction, commit or rollback with outcome | sqlite3, configuration, repository factories | Global shared connection, uncontrolled retry, network call in TX | FR-01–23/27; NFR-01/05/07 | TX-01–10, CT-01–10, lock/errors, isolation |
| CLI | authorized OS invocation + admin credentials → create permitted staff account | auth service, getpass, config | public endpoints, Student/Company creation, password arg | FR-04; NFR-02/04/05/06 | bootstrap race, invalid admin/role, no secret logs |
| Backup command | protected source/target config → verified backup/rotation/restore candidate | connection factory, SQLite Backup API, OS scheduler | copy active DB file alone, overwrite active DB on restore test | NFR-05, LR1-NFR-02/03 | backup/restore 8 runs, integrity checks |
| AI Adapter | sanitized DTO → untrusted structured result/error | provider client/config only (ЛР4) | DB access, write tools, auth data, direct route control | FR-24–26; NFR-06, LR1-NFR-04 | contract test with fake provider, redaction, timeout |

## 4. Структура майбутнього проєкту (не створені файли)

```text
app/
  main.py
  config.py
  domain.py
  security.py
  clock.py
  api/
    dependencies.py
    errors.py
    schemas.py
    auth.py
    profile.py
    internships.py
    applications.py
    notifications.py
    recommendations.py
  services/
    auth.py
    profile.py
    internships.py
    applications.py
    notifications.py
    recommendations.py
  data/
    db.py
    uow.py
    accounts.py
    profiles.py
    internships.py
    applications.py
    history.py
    notifications.py
    backup.py
  ai/
    adapter.py
  cli.py
tests/
  conftest.py
  unit/
  repository/
  api/
  concurrency/
  performance/
  ai/
docs/
  requirements.md
  architecture.md
  api-contract.md
  traceability.csv
  ai-log.md
  lab-01.md
README.md
pyproject.toml
.gitignore
.env.example
```

`__init__.py` та конкретні тестові файли додаються при реалізації; немає необхідності в окремому класі на кожний use case. Позначення paths у §4.5 — майбутні модулі, не URL. Recommendations modules/adapter — точка розширення ЛР4; core запуск не залежить від провайдера. Дані, backup, venv, локальні config/logs і секрети поза tracked tree. `.env.example` — тільки назви змінних/безпечні приклади, не credentials. Версії Python та залежностей зафіксувати в реалізації. Робоча БД задається конфігурацією, тести не використовують її за замовчуванням.

### 4.1. Призначення модулів

| Модуль | Призначення | FR / контроль |
|---|---|---|
| app/main.py | composition root, app factory, router registration, startup checks | FR-01–27; LR1-NFR-01 |
| app/config.py | paths, security defaults, timeout/feature configuration; без секретів у Git | FR-02/04/24–26; NFR-01/02/05 |
| app/domain.py | enum статусів/ролей, typed context/DTO, business exceptions, pure guards/normalizers | FR-01–27 |
| app/security.py | Argon2id, token entropy/digest, safe credential verification | FR-01–04 |
| app/clock.py | UTC, Europe/Kyiv, monotonic elapsed, injectable clock | FR-02/09–12/14/17/19/20/22/23/27 |
| app/api/dependencies.py | authenticate, request context, service factory | FR-02/03, protected FR |
| app/api/errors.py | safe status mapping; malformed/precedence за майбутнім API | FR-01–27 |
| app/api/schemas.py | input schemas з strict types, explicit response projections | FR-01–27 |
| app/api/auth.py | signup/login/logout | FR-01–03 |
| app/api/profile.py | own profile read/save | FR-05 |
| app/api/internships.py | catalogue/details, Company management, Moderator queue/actions | FR-06–09/16–20 |
| app/api/applications.py | apply/resume/submit, own list/history, candidates, transitions | FR-09–15/21/22/27 |
| app/api/notifications.py | dashboard notification projection / explicit Mark Read | FR-13/23 |
| app/api/recommendations.py | future AI request/result (ЛР4) | FR-24–26 |
| app/services/auth.py | signup/account/session, authenticate, RBAC, technical staff creation | FR-01–04 |
| app/services/profile.py | resultant validation, PATCH | FR-05 |
| app/services/internships.py | search/filter/details/eligibility, moderation + snapshot | FR-06–09/16–20 |
| app/services/applications.py | create/submit/withdraw, candidate projection, status commands, history/notification coordination | FR-09–15/21–23/27 |
| app/services/notifications.py | unread and mark-read, history read, dashboard composition | FR-13/15/23/27 |
| app/services/recommendations.py | provider-independent orchestration and privacy gate | FR-24–26 (ЛР4) |
| app/data/db.py | connection factory; per-connection FK, SQLite capability/PRAGMA checks | NFR-01/05; FR-01–23/27 |
| app/data/uow.py | transaction lifetime, repo binding, commit outcome | FR-01–23/27; NFR-05 |
| app/data/accounts.py | account/session/Company repositories; uniqueness | FR-01–04/16–21 |
| app/data/profiles.py | Student Profile repository | FR-01/05/21/24 |
| app/data/internships.py | Company-scoped records, catalogue/filters and moderation queries | FR-06–12/16–22/24–26 |
| app/data/applications.py | application row lookup, pair guard, status conditional update, candidate join | FR-09–15/21–23 |
| app/data/history.py | separate append/read repositories for both histories | FR-10/12/14/15/16–20/22/27 |
| app/data/notifications.py | own join, unread queries, unique insert, read_at update | FR-13/23 |
| app/data/backup.py | protected backup and restore verification | NFR-05 |
| app/ai/adapter.py | provider port/adapter and typed result (ЛР4) | FR-24–26 |
| app/cli.py | bootstrap, authorized staff create, backup/restore test command | FR-04; NFR-05 |
| tests/conftest.py, tests/* | synthetic fixtures, temp DB, clock/adapter stubs, unit/integration/race/performance | FR-01–27; all NFR |
| docs/*, README.md, pyproject.toml, .gitignore, .env.example | specification, reproducible environment, future API/traceability, no secrets | LR1-NFR-01–03 |

### 4.5. FR → Architecture Component


| FR | Назва | API (app/api) / технічний вхід | Service (app/services) | Data (app/data) | Фаза / майбутній тест (NOT RUN) |
|---|---|---|---|---|---|
| FR-01 | Самореєстрація | auth | auth | accounts + profiles | ЛР2/ЛР3; TX-01/02; SG-01/02; duplicate signup |
| FR-02 | Вхід і сесія | auth, dependencies | auth | accounts (session) | ЛР2/ЛР3; DT-04; expiry/revoke |
| FR-03 | Рольовий доступ і вихід | auth, dependencies | auth / RBAC | accounts (session) | ЛР2/ЛР3; 401/403/404; TC-AC-10.5 |
| FR-04 | Адміністративне створення акаунтів | CLI (no router) | auth | accounts | ЛР2/ЛР3; bootstrap/admin-only role creation |
| FR-05 | Профіль студента | profile | profile | profiles | ЛР2/ЛР3; PT-01–14, profile resultant validation |
| FR-06 | Каталог Published | internships | internships | internships + accounts | ЛР2/ЛР3; Published-only + expired card; empty |
| FR-07 | Пошук і фільтри | internships | internships | internships | ЛР2/ЛР3; DT-16, exact technology, AND |
| FR-08 | Деталі практики | internships | internships | internships + accounts | ЛР2/ЛР3; Published/Closed direct link; private 404 |
| FR-09 | Доступність Apply | internships / applications | internships / applications | internships + applications | ЛР2/ЛР3; DT-10; apply reasons; pair guards |
| FR-10 | Створення заявки | applications | applications | applications + internships + history | ЛР2/ЛР3; TX-03; Draft/Submitted; initial event |
| FR-11 | Унікальність і повторна подача | applications | applications | applications | ЛР2/ЛР3; partial UNIQUE; reapply/duplicate race |
| FR-12 | Відновлення та Submit чернетки | applications | applications | applications + internships + history | ЛР2/ЛР3; TX-04; resume/no-op/submit; Closed |
| FR-13 | Власні заявки та Dashboard | applications / notifications | applications / notifications | applications + internships + notifications | ЛР2/ЛР3; own dashboard empty; unread projection |
| FR-14 | Відкликання | applications | applications | applications + history | ЛР2/ЛР3; A02–04; terminal and stale refusal |
| FR-15 | Деталі та історія заявки | applications | applications / notifications | applications + history | ЛР2/ЛР3; S11 read-only; AT-01–05 |
| FR-16 | Створення та редагування Internship | internships | internships | internships + history | ЛР2/ЛР3; TX-06/09, Draft create/edit; invalid PATCH |
| FR-17 | Передача на модерацію | internships | internships | internships + history | ЛР2/ЛР3; I01/I02; snapshot; review_revision |
| FR-18 | Керування власними практиками | internships | internships | internships + accounts | ЛР2/ЛР3; own management, all 5 states |
| FR-19 | Черга та модерація | internships | internships | internships + history | ЛР2/ЛР3; I03/I04, TX-07; CT-07/08; no candidates |
| FR-20 | Закриття практики | internships / applications | internships / applications | internships + applications + history | ЛР2/ЛР3; I05; TX-06; CT-05; CLOSED-01–08 |
| FR-21 | Список кандидатів | applications | applications | applications + profiles + internships | ЛР2/ЛР3; 7 fields; Draft hidden; Withdrawn read-only |
| FR-22 | Відбір кандидатів | applications | applications | applications + history + notifications | ЛР2/ЛР3; A05–09; expected_status; TX-05/08 |
| FR-23 | Accepted-повідомлення | notifications / applications | notifications / applications | notifications + applications + history | ЛР2/ЛР3; NT-01–07; atomic Accepted |
| FR-24 | AI-запит і рекомендації | recommendations | recommendations + AI adapter | profiles + internships (read only) | ЛР4; AI-P01/02; sanitized payload; stub success |
| FR-25 | AI-прозорість і ручна подача | recommendations | recommendations + AI adapter | internships (read only) | ЛР4; disclaimer; no writes; manual apply separate FR-10 |
| FR-26 | AI-порожній результат і збій | recommendations | recommendations + AI adapter | internships (read only) | ЛР4; stub empty 200, failure 503; core unaffected |
| FR-27 | Журнал життєвих циклів | applications / internships | applications / internships / notifications | history + application/ internship repos | ЛР2/ЛР3; AT-01–05; initial/transition only; order |

Трасування UI є окремою перевіркою, FR-27 включає історію Internship без нового продуктового UI. Матриця FR → API/CLI/UI → test — [traceability.csv](traceability.csv).

## 5. ER-модель і фізичний дизайн SQLite

### 5.1. ER Diagram

Діаграма генерується з таблиць полів requirements §6.1.3–11; 9 сутностей, 68 атрибутів (reference — generated column, не додаткове поле). PK/FK/UK відображено, nullable і constraints наведено нижче. Умовні кардинальності Account залежать від role. Історія при створенні завжди має початковий запис; Accepted має рівно одне повідомлення, інші статуси — жодного. SQLite constraints забезпечують верхні межі та FK, мінімум дочірніх записів і стан-залежні інваріанти — транзакційний Service.

```mermaid
erDiagram
    USER_ACCOUNT ||--o| STUDENT_PROFILE : student_role
    USER_ACCOUNT ||--o| COMPANY : company_role
    USER_ACCOUNT ||--o{ SESSION : owns
    STUDENT_PROFILE ||--o{ APPLICATION : submits
    COMPANY ||--o{ INTERNSHIP : owns
    INTERNSHIP ||--o{ APPLICATION : receives
    APPLICATION ||--|{ APPLICATION_STATUS_HISTORY : records
    INTERNSHIP ||--|{ INTERNSHIP_STATUS_HISTORY : records
    APPLICATION ||--o| ACCEPTED_NOTIFICATION : produces
    USER_ACCOUNT {
        INTEGER id PK "not null"
        TEXT email UK "not null"
        TEXT password_hash "not null"
        TEXT role "not null"
        TEXT created_at "not null"
    }
    STUDENT_PROFILE {
        INTEGER student_id PK, FK "not null"
        TEXT full_name "nullable"
        TEXT academic_group "nullable"
        TEXT contact_email "nullable"
        TEXT phone_number "nullable"
        TEXT skills "not null; JSON"
        TEXT interests "not null; JSON"
        TEXT created_at "not null"
        TEXT updated_at "not null"
    }
    COMPANY {
        INTEGER id PK "not null"
        INTEGER representative_id FK, UK "not null"
        TEXT name "not null"
        TEXT created_at "not null"
    }
    INTERNSHIP {
        INTEGER id PK "not null"
        INTEGER company_id FK "not null"
        TEXT status "not null"
        TEXT title "nullable"
        TEXT direction "nullable"
        TEXT technology_stack "not null; JSON"
        TEXT description "nullable"
        TEXT responsibilities "nullable"
        TEXT requirements "nullable"
        INTEGER places "nullable"
        TEXT location "nullable"
        TEXT work_format "nullable"
        TEXT duration "nullable"
        TEXT mentor_contact "nullable"
        TEXT deadline "nullable"
        INTEGER review_revision "not null"
        TEXT last_rejected_snapshot "nullable; JSON"
        TEXT last_rejection_comment "nullable"
        TEXT created_at "not null"
        TEXT updated_at "not null"
    }
    APPLICATION {
        INTEGER id PK "not null"
        INTEGER student_id FK "not null"
        INTEGER internship_id FK "not null"
        TEXT reference UK "not null; generated VIRTUAL"
        TEXT status "not null"
        TEXT submitted_at "nullable"
        TEXT created_at "not null"
        TEXT updated_at "not null"
    }
    SESSION {
        INTEGER id PK "not null"
        INTEGER user_id FK "not null"
        BLOB token_hash UK "not null"
        TEXT created_at "not null"
        TEXT expires_at "not null"
        TEXT revoked_at "nullable"
    }
    APPLICATION_STATUS_HISTORY {
        INTEGER id PK "not null; AUTOINCREMENT"
        INTEGER application_id FK "not null"
        TEXT previous_status "nullable"
        TEXT new_status "not null"
        TEXT changed_at "not null"
        TEXT initiator_role "not null"
    }
    INTERNSHIP_STATUS_HISTORY {
        INTEGER id PK "not null; AUTOINCREMENT"
        INTEGER internship_id FK "not null"
        TEXT previous_status "nullable"
        TEXT new_status "not null"
        TEXT changed_at "not null"
        TEXT initiator_role "not null"
    }
    ACCEPTED_NOTIFICATION {
        INTEGER id PK "not null"
        INTEGER application_id FK, UK "not null"
        TEXT created_at "not null"
        TEXT read_at "nullable"
    }
```

### 5.2. Фізичні обмеження (не DDL)

Усі назви, типи, nullable, джерело і default — нормативні таблиці requirements §6.1.3–11. Для всіх ID — INTEGER PRIMARY KEY із додатністю, system-generated; `student_profile.student_id` отримує вже згенерований Account ID, не окрему генерацію. Для історій INTEGER PRIMARY KEY AUTOINCREMENT, щоб автоматично видані committed ID зростали й не перевикористовувалися навіть після випадкової втрати запису; історія append-only, фізичне видалення відсутнє. Системний `sqlite_sequence` — внутрішня таблиця SQLite, не десята сутність. Без MAX+1. Зв’язки не nullable. Для всіх FK: **ON DELETE RESTRICT, ON UPDATE RESTRICT**, immediate, кожне connection з foreign_keys=ON до BEGIN. RESTRICT відхиляє операцію одразу, NO ACTION зазвичай при завершенні statement/transaction; обрано RESTRICT як чітке блокування зміни parent key, оскільки ID immutable. FK не запобігає прямому видаленню child; тому відсутні бізнес-delete repositories/routes, Service не експонує delete Application/history/notification, host доступ обмежено. Технічне очищення Session окреме, не каскадне. Це закриває DEF-10 на рівні специфікації.

| Таблиця | PK / FK / UNIQUE | NOT NULL, DEFAULT, CHECK (підсумок) | Міжрядкові й міжтабличні guards Service |
|---|---|---|---|
| user_account | id PK; email UNIQUE (binary над нормалізованим значенням) | Усі 5 NOT NULL; роль ∈ 4 технічних значень; email 1..254; password_hash непорожній PHC Argon2id; created_at UTC | Незмінна role/email, Signup лише 2 ролі, CLI лише Moderator/Admin; глобальний duplicate guard |
| student_profile | student_id PK/FK→user_account.id | NOT NULL student_id, skills, interests, created_at, updated_at; решта nullable; skills/interests default []; length full_name 1..150, academic_group 1..50, contact_email ≤254, phone ≤32 якщо non-null; JSON arrays | Роль Student, рівно один Profile на Student; повні ПІБ/group при явному Save, не при Signup; нормалізація та телефон §6.1.2 |
| company | id PK; representative_id FK→user_account.id UNIQUE | Усі 4 NOT NULL; name 1..200, не UNIQUE | Рівно одна Company для Company Representative; role match, атомарне створення |
| internship | id PK; company_id FK→company.id | NOT NULL id/company_id/status/technology_stack/review_revision/created_at/updated_at; status default Draft; stack []; revision 0, nonnegative; nullable title/direction/description/responsibilities/requirements/places/location/work_format/duration/mentor_contact/deadline/snapshot/comment. CHECK status 5 enum; positive integer places; format Remote/Office; текстові межі §6.1.6; дата ISO; snapshot valid object or null; comment ≤500 | Complete required fields/stack nonempty у Pending Review, Published, Closed; Rejected may be incomplete after saved changes; status guard, revision +1 I01/I02, comparison I02; no auto-close by Places |
| application | id PK; student_id FK→student_profile.student_id; internship_id FK→internship.id; reference UNIQUE generated | NOT NULL усі крім submitted_at; enum 7 status; Draft тоді й тільки тоді, коли submitted_at null; reference derives from id; created/updated UTC | Partial unique pair (див. §5.4), deadline/Published на create/submit, expected_status, terminal immutable; no physical delete |
| session | id PK; user_id FK→user_account.id; token_hash UNIQUE | NOT NULL усі крім revoked_at; token_hash BLOB рівно 32 bytes, UTC created/expiry; expiry exactly +24h (Service); revoked_at nullable, без нерівності до created_at при clock regression | Тільки продуктова роль має API session; current Logout once; clock policy §6.2; expiry/revocation server-side |
| application_status_history | id PK AUTOINCREMENT; application_id FK→application.id | NOT NULL крім previous_status; 7 enum previous/new (null лише initial), role Student/Company Representative; previous ≠ new для transition; initial previous=null, new=Draft/Submitted | Одне initial + одна подія на успішний перехід, append-only, точний actor/status; TX-03–05/08 |
| internship_status_history | id PK AUTOINCREMENT; internship_id FK→internship.id | NOT NULL крім previous_status; 5 enum previous/new; role Company Representative/Moderator; previous ≠ new; initial null→Draft | Одне initial + один event на transition; TX-06/07 |
| accepted_notification | id PK; application_id FK→application.id UNIQUE | NOT NULL id/application_id/created_at; read_at nullable default null; без CHECK read_at ≥ created_at | Exactly one тільки Accepted; owner через Application, Mark Read once, no GET mutation; TX-08/10 |

SQLite має dynamic typing; перевірити типи INTEGER/TEXT/BLOB через CHECK із typeof для критичних полів, а також strict Python/Pydantic validation, оскільки affinity може перетворити рядок на integer ще до CHECK. CHECK із nullable має явну гілку null, NOT NULL окремо; `CHECK` сам по собі не відхиляє NULL. Для дат: форма TEXT плюс валідність календаря в Service (не довіряти лише date() SQLite); UTC ISO з єдиною точністю, фактичний час. Для рядків — межі після нормалізації, Service перевіряє Unicode code points; DB length — додатковий guard, не повний валідатор. Заборона NUL/control у полях, якщо це необхідно для узгодження довжин та безпечного відображення, потребує окремої валідаційної політики API; не вводити новий бізнес-ліміт мовчки. Не дублювати SRS state machine у CHECK transition: CHECK захищає допустиме значення, Service відповідає за переходи, ownership, completeness, timestamps, audit. Історія initial і кількість notification/history контролюються спільною TX; UNIQUE на notification запобігає дублюванню, а не гарантує наявність без Service.

**JSON TEXT:** canonical serialized arrays для skills/interests/technology_stack; `json_valid`, `json_type` array, `json_array_length` ≤50; для nullable snapshot — null або валідний JSON object. Перевірка shape має бути безпечною для malformed JSON (CASE або еквівалент; не покладатися на short-circuit AND). Service перевіряє всі елементи string 1..100, trim, Unicode casefold dedup зі збереженням першої появи, до 50 вхідних елементів, explicit null заборонено. Snapshot — точні 12 editable fields, canonical typed values; порівняння структурне, не raw JSON bytes. Порядок списків і display case значущі, whitespace-only або дублікати, що не змінюють результат нормалізації, не виправлення. Не створювати lookup tables. Для технологій початково точний membership після JSON decode + casefold у Service, над відфільтрованими Published rows; не LIKE JSON, не SQLite NOCASE для Unicode. Текстовий пошук title/description/requirements Unicode case-insensitive, інші фільтри AND, Company ID, Direction exact, format enum. `json_each` + deterministic Python normalization UDF може бути оптимізацією після вимірювання; не обов'язкова залежність/зміна контракту.

### 5.3. Application reference і runtime SQLite

**Рішення D-68:** VIRTUAL generated TEXT NOT NULL UNIQUE, вираз `printf('APP-%06d', id)` (опис виразу, не міграція). Використовує INTEGER PRIMARY KEY, не ROWID напряму, scalar deterministic built-in, без зовнішніх таблиць. Ширина 6 — мінімальна, ID 1→APP-000001, 999999→APP-999999, 1000000→APP-1000000. Ніякого MAX+1, ручного counter чи другого UPDATE. Клієнт не передає reference; read-only у всіх контекстах. SQLite допускає generated column з UNIQUE, NOT NULL та індексом, але не як PK; VIRTUAL обчислюється при читанні, індекс забезпечує unique lookup, STORED потребував би фізичного збереження та не допускає простого ALTER ADD [T1]. Це 8 атрибутів Application і 68 загалом, хоча reference не звичайна writable persisted колонка. `table_xinfo`, а не лише `table_info`, у майбутній перевірці schema; перевірити межі формату й реальну підтримку `printf` у runtime. ID immutable; без Delete Application reference не перевикористовується.

| Можливість | Мінімум SQLite / умова | Доказ |
|---|---|---|
| INTEGER PRIMARY KEY / explicit transactions, BEGIN IMMEDIATE | базові можливості SQLite 3; перевірити відкриття write TX | T2, T3 |
| Foreign keys | 3.6.19, build без OMIT_FOREIGN_KEY/OMIT_TRIGGER; ON на кожному connection | T4 |
| Partial UNIQUE index | 3.8.0 | T5 |
| JSON functions | 3.9.0 з JSON1 extension; **3.38.0** built-in за замовчуванням (може бути OMIT_JSON) | T6 |
| Generated columns | 3.31.0; VIRTUAL, UNIQUE допустимі | T1 |
| Backup API | 3.6.11; Python sqlite3.Connection.backup з Python 3.7 | T3, T7 |
| WAL | 3.7.0; для multi-connection WAL використати виправлену збірку, див. §6.3 | T8, T9 |

**Функціональний мінімум — SQLite 3.38.0** з доступними JSON/foreign keys; не твердження, що це безпечна остання версія. Встановлювати підтримувану виправлену версію, а не стару лише за мінімумом. Проєктний startup preflight (NOT RUN): прочитати `sqlite3.sqlite_version` / version_info у фактичному Python, перевірити foreign_keys=1, JSON valid/type/array_length, generated/partial index capability у тимчасовій DB, наявність transaction/backup API, `zoneinfo` для Europe/Kyiv. При відсутності функції — відмова запуску з безпечним діагностичним повідомленням для оператора, не silent downgrade. На комп’ютері одного учасника зафіксовано SQLite 3.50.4, що відповідає мінімуму за номером версії. Повний runtime preflight залишається NOT RUN.

### 5.4. Індекси та інваріанти

Індекс — проектний, не виміряна оптимізація. PK INTEGER використовує rowid; UNIQUE constraints на email, representative_id, reference, token_hash та notification.application_id дають індекси автоматично. Не створювати дублікати.

| Індекс / таблиця | Вид / колонки | Мета |
|---|---|---|
| PK усіх дев’яти | INTEGER PK (profile shared PK) | lookup ID / joins |
| user_account email | UNIQUE(email) | нормалізований Signup/Login, race duplicate |
| session token_hash | UNIQUE(token_hash) | authenticate opaque token digest |
| company representative_id | UNIQUE(representative_id) | one company per rep; owner lookup |
| application reference | UNIQUE(reference), generated | lookup candidate command by reference без student_id |
| accepted_notification application_id | UNIQUE(application_id) | exactly one, join owner |
| ix_session_user | (user_id) | FK lookup / session maintenance |
| ix_session_expiry | (expires_at) | bounded cleanup expired rows |
| ix_internship_company_status | (company_id, status, id) | S08 own practices/status; FK company prefix |
| ix_internship_status_deadline | (status, deadline, id) | S04 Published/expired and S10 queue; не фільтрувати expired з каталогу |
| ix_application_student | (student_id, status, internship_id) | S06/S02 all own applications, filter statuses; FK student prefix |
| ix_application_internship | (internship_id, status, student_id) | S09 own Internship candidate rows, FK internship prefix |
| ux_application_blocking_pair | UNIQUE(student_id, internship_id) WHERE status ∈ Draft, Submitted, Under Review, Interview, Accepted | BR-03, D-55: максимум одна блокуюча заявка, незалежно від порядку гонки; не забороняє Rejected/Withdrawn історію |
| ix_application_history_order | (application_id, changed_at, id) | S11 display; FK parent prefix; ID order окремо за потреби |
| ix_internship_history_order | (internship_id, changed_at, id) | audit display/diagnostics, FK prefix |
| ix_notification_unread | (application_id, created_at, id) WHERE read_at IS NULL (PROPOSED candidate) | unread subset join by own applications; UNIQUE(application_id) вже lookup, тому додавати лише за користі EXPLAIN/benchmark |

Для latest unread спочатку join Application student_id та notification application_id, фільтр `read_at IS NULL`, order created_at DESC/id DESC; count з тієї ж read snapshot. Частковий unread індекс може дублювати UNIQUE префікс, тому **не створювати в базовій схемі** без доказів. Пошук substring та membership JSON може потребувати scan (1000 практик); не додавати FTS або нормалізовані довідники без погодження. За EXPLAIN QUERY PLAN і профілем NFR-01 переглянути індекси, надлишкові підвищують write cost. Статистику зібрати на synthetic dataset, not claim optimized.

## 6. Технічні рішення та експлуатація

### 6.1. Auth, email, CLI і секрети

**Argon2id:** `argon2-cffi.PasswordHasher` із явним Type.ID, random salt 16 bytes, hash_len 32 bytes, memory_cost 65536 KiB (64 MiB), time_cost 3, parallelism 1 як початковий DESIGN. OWASP мінімум 19 MiB, t=2, p=1 [T10]; бібліотека підтримує ці параметри [T11]. Це не benchmark і не доведений optimal cost. Заміряти signup/login при 10 одночасних клієнтах (окремо CPU/memory/latency); приблизно 640 MiB лише KDF для 10 паралельних задач з таким memory cost, тому обмежувати виконання через bounded worker/concurrency capacity без нових продуктових функцій; конкретна межа за вимірюванням. Не знижувати нижче обґрунтованого baseline лише задля швидкості. Зберігати PHC encoded salted hash; plaintext password 15–128 code points без trim/normalization, не log, не persist, не повертати. KDF перед BEGIN IMMEDIATE для signup/staff create, щоб не тримати writer lock; email uniqueness повторно у TX. Login: lookup normalized email, verify PHC поза write TX, загальна 401 при mismatch/unknown (для unknown розглянути dummy verification однакового cost як пом’якшення timing; не гарантує відсутність enumeration); створення Session лише після успішної перевірки, role з DB. Істотна зміна KDF/rehash policy — наступне погодження (password reset/change не входить у scope).

**Email:** `email-validator` з `check_deliverability=False` (T12), синтаксична перевірка не підтверджує існування адреси; trim/lower для login identity згідно D-32; валідований нормалізований результат бібліотеки треба узгодити з політикою D-32 (Unicode normalization/IDNA не повинні створювати другий непослідовний ключ). DESIGN: canonical login = trim/lower (не змінювати agreed identity), library перевіряє syntax, не використовувати її `normalized` як другий identity transform; Contact Email — trim, display case збережено, optional. Вимірювати ≤254 Unicode code points після agreed normalization; library може бути суворішою щодо RFC/байтів та special-use domain — зафіксувати fixtures й помилки 422 у API, не вважати будь-який синтетичний домен валідним; DNS не викликати. Duplicate signup 409 generic, wrong login 401 generic; HTTP-code enumeration ризик лишається D-38.

**Session:** стандартна `secrets.token_bytes(32)` або `token_urlsafe(32)` для ≥256 біт entropy; при URL-safe representation hash саме канонічної переданої ASCII token string (SHA-256 BLOB 32 bytes), не зберігати сирі token bytes. Генерувати перед TX, вставка digest UNIQUE у TX-01/02 або login transaction; колізія digest не є email conflict, технічна помилка/обмежена regeneration до commit без розкриття. Відповідь тільки після підтвердженого commit: token один раз + role/expires_at у дозволеному Auth result; точний API schema пізніше. Bearer → strict syntax/size, digest → lookup session + account, `revoked_at IS NULL`, UTC now < expires_at, clock policy §6.2; рівно expiry — 401. Роль та company/student context з DB, не payload. Auth dependency передає typed context, Service повторно перевіряє session/role/ownership в актуальній TX для writes (logout race: рішення за порядком транзакцій), read checks у read snapshot; Logout умовно заповнює revoked_at, не чіпає інші сесії. Не refresh. Tokens у клієнті — тільки volatile memory на період роботи (Swagger persistence off, no URL/query/localStorage, не копіювати в shell history/скріни); при reload може знадобитися Login. TLS у deployment; localhost HTTP лише умовний виняток із synthetic data. Захист від XSS/CSRF залежить від майбутнього UI, Bearer не cookie; не заявляти абсолютну безпеку. Логи тільки coarse event/status/correlation без Authorization, body credentials, email/phone, hash, prompt; disable verbose HTTP logging, redact exception context; secrets через env/OS permissions, `.gitignore`, secret scan файлів та історії.

**Session retention (APPROVED initial policy D-83):** щоденна технічна команда очищає лише давно expired/revoked sessions після 7 діб (початкове retention, не нова бізнес-вимога), у bounded batch TX; expiry/revoke enforce незалежно від cleanup. При clock anomaly не очищати до перевірки годинника; не видаляти Account, Application або history; backup містить digest/hash і є конфіденційним. Відновлення backup може повернути старі session rows: під час контрольованого promotion restored DB обов’язково revoke всіх restored sessions до відкриття API (APPROVED D-83); isolated restore test не впливає на active sessions. Немає public session management UI.

**CLI / bootstrap:** тільки локальний OS-доступ до довіреного хоста і захищеного config/DB, interactive secret via `getpass`, не аргументи CLI/env history/stdout. One-time bootstrap запускається в maintenance mode, до першого admin; у BEGIN IMMEDIATE перевірити відсутність System Administrator, вставити один Account role=System Administrator із глобальним unique email, commit; якщо вже є — refuse, повторна/concurrent спроба не створює другого «першого». Не створювати API Session для admin. Наступні staff creations — локальний CLI просить login/password адміністратора (verify hash; роль саме System Administrator з DB), нові email/password та role лише Moderator/System Administrator; KDF поза write TX, recheck admin ID/role у TX, duplicate 409 semantics як domain conflict, CLI exit failure без HTTP. Student/Company через CLI заборонені. OS privilege є необхідною межею довіри, не повною заміною admin credential. Фізичний доступ до DB в обхід CLI не продуктове право; мінімальні права, конфігурація/backup захищені. Audit history тільки status events, не вигадувати окрему staff audit entity.

### 6.2. Час, історія та clock regression

| Поняття | Рішення | Межі |
|---|---|---|
| Фактичний UTC | aware UTC, однакова ISO точність (DESIGN: microseconds + Z); запис саме wall clock у момент операції, після lock перед guard/write | Не clamp/backdate і не підміняти actual time monotonic counter |
| UI chronological display | ORDER BY changed_at ASC, id ASC; latest unread created_at DESC, id DESC | При backward clock часовий порядок може відрізнятися від переходів; це зафіксоване обмеження, UI не отримує додаткові поля без погодження |
| Фактичний порядок persisted transitions | окремо в кожній історії за ID ASC, INTEGER PRIMARY KEY AUTOINCREMENT, один writer, вставка event у TX зі статусом | ID відображає порядок успішно збережених подій у межах відповідної таблиці/ресурсу, не глобальний порядок між двома histories; rollback gaps допустимі, ID не час |
| Порядок транзакцій | lock acquisition + commit послідовні для writes; один event на ресурс/command; ID allocated у transaction | Порядок старту HTTP/clock не визначає переможця гонки |
| Deadline Europe/Kyiv | server wall UTC → IANA timezone Europe/Kyiv → локальна дата; inclusive, `local_today ≤ deadline`; момент початку наступної доби вже недоступний; DST не +24h UTC | Перевірити після write lock безпосередньо перед операцією, не час клієнта; clock anomaly handling нижче |
| Session 24h | UTC created_at + 24h, порівняння now < expires_at, revoked_at null | Не локальні календарні 24h; відступ годинника може подовжити TTL, потрібна fail-safe operational policy |
| Elapsed / latency | `time.monotonic()` для budget і detection in-process | Не timestamp і не persisted across restart |

**Clock policy (APPROVED D-82; tolerance DESIGN):** простий один процес (API+CLI окремо, clock check для кожного) тримає пару last UTC + monotonic reading у пам’яті; при помітному відступі UTC (DESIGN tolerance 1 s для NTP jitter, погодити/виміряти), переході UTC назад за created_at session або недоступній zoneinfo — сигнал оператору без PII. Не коригувати збережений час. До підтвердження коректності годинника не виконувати time-dependent writes (Apply/Submit/Signup/Login тощо), auth не приймає session із now < created_at, для виявленої аномалії fail closed для protected API (500 CLOCK_UNSAFE без витоку; api-contract §7). Logout за можливості через контрольований адміністративний recovery, не новий public route. Після підтвердженого усунення аномалії операційна процедура обов’язково анулює активні сесії до відкриття API; APPROVED D-82, не нормальний Logout. Перевіряти time sync при старті; in-process monotonic comparison не виявляє всі регресії між перезапусками. Не додавати таблицю watermark або окрему time service. Ризик між перезапусками явно лишається; залишковий ризик detection між restart документовано D-82. Audit UTC може зменшуватися: видалити будь-які безумовні inequality CHECK `updated_at/changed_at/read_at/revoked_at ≥ created_at`; причинний порядок дій визначають TX та ID. `expires_at` завжди арифметично created_at+24h. Тест CLK-01: fake clock backward, same-timestamp ties, ID order, actual UTC, expiry/Deadline, restart limitation. NOT RUN.

### 6.3. Concurrency, UoW і продуктивність

**Connection policy (DESIGN):** синхронний sqlite3 в sync FastAPI handlers (worker thread); один connection на коротку operation/UoW, відкривати й закривати в тому ж thread, `check_same_thread` не вимикати для shared connection. Не робити блокуючий SQL у async event loop; AI network call (ЛР4) поза connection/write TX. Connection factory використовує explicit transaction mode (для цільового Python 3.14 `autocommit`/legacy isolation settings явно узгодити; рекомендовано legacy `isolation_level=None` з explicit BEGIN/COMMIT/ROLLBACK, не покладатися на default implicit transactions); parameterized SQL, foreign_keys=ON перевірити до BEGIN, row factory typed mapping. UoW володіє connection, транзакцією та repos; repository не commit самостійно. Read multi-query projections — одна коротка consistent read transaction, закрити до serialization/AI. Write — BEGIN IMMEDIATE, reread auth/owner/status/revision/pair/deadline, normalized candidate, conditional update check rowcount, append history, notification, commit, потім response; при підтвердженій відмові rollback. За невизначеного commit не blind retry, requirements §6.11 E-21; API §8; DEF-09 FIXED IN SPECIFICATION. TX-01–10 карта нижче.

**Journal:** WAL може дозволити readers паралельно з одним writer, не робить SQLite multi-writer; вимагає local filesystem, захищених WAL/SHM і checkpoint management. Офіційна документація [T8,T9] повідомляє WAL-reset bug у версіях до 3.51.2 включно, виправлений у 3.51.3 і в окремих backport builds. DESIGN: WAL лише на підтвердженій виправленій SQLite (3.51.3+ або офіційно виправлений backport), не вмикати неперевірену збірку; початковий fallback journal DELETE з тим самим контрактом, вимірювати contention, обрати документовано. Пріоритет durability (DESIGN `synchronous=FULL`, не вимикати); WAL checkpoint під controlled maintenance, короткі readers, не зберігати DB на network share. Мінімум функцій SQLite 3.38.0 не дорівнює безпечному WAL baseline. Для локально зафіксованої SQLite 3.50.4 діяти за LR2-D-01: використовувати DELETE, доки наявність виправлення WAL-reset bug не підтверджено. Перевірка режиму та capabilities NOT RUN.

**Lock/retry budget — проєктні стартові параметри, не benchmark:** request deadline контрольних NFR-01 операцій 950 мс internal target (залишити ≈50 мс зовнішньому overhead; приймання все одно кожна успішна <1000 мс). `busy_timeout` початково 100 мс або менше за remaining budget; максимум 1 повтор BEGIN на BUSY до будь-якого запису після 20–40 мс bounded jitter, максимум 2 спроби. Усього lock wait/backoff ціль ≤240 мс, з урахуванням усіх statement/commit waits, не тільки BEGIN. Перед кожним потенційним wait обмежити remaining budget; якщо після отримання lock потрібна довша робота — не робити blind retry; rollback лише коли точно не committed. Один deadline monotonic для операції, включає read/processing/commit/response. `busy_timeout` не гарантує hard request deadline, OS scheduling/commit IO може перевищити; не відкидати повільні успішні вимірювання й не видавати timeout/500 за виконання NFR. Не retry після response/unknown commit або після committed write; повтор повної TX лише при відомому rollback і повторних guards, проєктно обмежити тільки pre-write BUSY для простоти. SQLITE_LOCKED може вказувати на власний connection/statement issue; не нескінченно retry; SQLITE_BUSY/LOCKED exhaustion → безпечна 500 infrastructure error (D-60), не 409. Внутрішня політика деталізації 500 у API. IntegrityError: лише встановлений duplicate normalized email/блокуюча pair/expected-state conflict → 409; інші FK/CHECK/NOT NULL на валідному business input — 500, rollback, operator diagnostic без data leak; не розпізнавати лише за рядком SQL exception. Підтвердити constraint і reread state за дозволеним контекстом, без розкриття чужих записів. Невалідний client input → 422 до write. Не вводити 503 для DB (погоджений лише AI).

**Performance:** NFR-01 залишається суворим: 1000 Internship, 1000 Student, 5000 Application, 10 concurrent clients, 20 warm-up, ≥100 вимірюваних запитів на сценарій, min/average/max/p95/error count, restore fixture перед state transitions, кожна успішна <1000 мс. Сценарії catalog/search + allowed Application/Internship changes; вимірювати wall response elapsed monotonic, записувати профіль hardware, Python/SQLite, journal, worker, index plans, lock counts, response size та errors. 100 операцій не мають перетворюватися на repeated status 409. Не вважати p95 або average заміною max; окремо KDF timing та memory. Якщо load не витримано — tune query/index, короткі TX, KDF concurrency, journal/timeout, потім розгляд PostgreSQL через ADR revision, без зняття вимоги.

### 6.4. Межі TX-01–10 і паралельні зміни

| TX | Service / Repository | Atomic scope / контроль |
|---|---|---|
| TX-01 Student Signup | auth / accounts + profiles | Account + Profile + Session; email uniqueness; token після commit |
| TX-02 Company Signup | auth / accounts | Account + Company + Session; name/role, FK/unique; token після commit |
| TX-03 Application create | applications / applications + internships + history | own context, Published + deadline + pair guard, generated reference + initial history |
| TX-04 Draft Submit | applications / applications + internships + history | expected Draft, owner, deadline/Closed/pair, submitted_at once, history |
| TX-05 Application transition | applications / applications + history | expected_status, role/owner, allowed A01–09, conditional update and history; TX-08 included on Accept |
| TX-06 Internship create/transition | internships / internships + history | create Draft+initial; I01–05 guards; revision increment/compare; Close never rewrites existing Application |
| TX-07 Reject | internships / internships + history | pending revision, snapshot + last comment + Rejected + history; no partial data |
| TX-08 Accept | applications / applications + history + notifications | Interview and expected_status, status + history + one unread notification; same UTC event |
| TX-09 PATCH | profile/internships / corresponding repo | reread current, merge allowed patch, normalize and validate resultant whole object, actual changes only; timestamps unchanged on no-op |
| TX-10 Logout/Mark Read | auth/notifications / accounts/notifications | own scoped session/read marker; conditional update once, repeat Mark Read 200; GET no writes |

Six races from requirements §6.3.3: duplicate pair → one blocking Application; double Submit → one transition/history; Accept vs Withdraw → one terminal state; Approve vs Reject → one command per matching cycle; Close vs Submit → transaction order determines if submit allowed, no retroactive rewrite; duplicate normalized email → one Account with all related records. Additional stale cycle: A opens revision 1, B rejects, resubmit revision 2; old Approve/Reject → 409 (known-cycle policy D-81; unknown cycle 404). Stale Application Reject from Under Review after Interview → expected mismatch 409 even if target allowed. All failures preserve rows, times, history; uncertain outcome distinguished. State guards inside TX; no new transitions.

**Concurrent PATCH (APPROVED D-79):** BEGIN IMMEDIATE serializes DB operations but does not prevent stale client form overwriting same field. Погоджено last-write-wins *per supplied field*: reread under lock, omission remains unchanged, different fields merge, same field last committed value wins, resultant validation atomic. No-op normalized PATCH 200; no timestamp/history changes. A stale form sending full body can overwrite recent edits, even if UI did not intend to; no false promise of lost-update protection. Optimistic concurrency alternative version field/ETag or expected revision for profile/internship edit (review_revision tracks moderation only, updated_at is not guaranteed monotonic). Version fields would change 68-field contract, not adopted without evidence/approval; conditional update for status already required, not general edit version. LWW погоджено; optimistic mechanism не додається. Future test two clients editing distinct/same fields and transition vs PATCH (if Send wins, PATCH rejects 409; if valid edit wins, Send sees persisted state). No new fields in this draft.

### 6.5. Backup / restore

Design: protected local data directory outside Git/web root (config `data_dir`, e.g. OS-private application data), active DB separate from `backups/`; OS file ACL only runtime account/backup operator, directory permissions least privilege; no raw DB/WAL/SHM/backups/logs in Git, include patterns in .gitignore and future secret scan. SQLite Backup API via Python Connection.backup from live source to new destination connection; do not copy active DB file while WAL/transaction exists. Dedicated CLI `backup` concept invoked daily by OS scheduler (Windows Task Scheduler / Linux cron or systemd timer), no Celery, no public API; run at low load, single maintenance instance via scheduler lock, bounded backup failure and secure alert/log without data. Start from valid configured path; use unique UTC filename `sim-backup-YYYYMMDDTHHMMSSZ-<random suffix>.sqlite`, write temporary file in protected backup dir, validate `integrity_check` + `foreign_key_check`, close/flush as supported, rename atomically to final in same filesystem only after success; failure keeps old backups, no rotation on failed copy. Rotation keeps seven latest *successful* verified backups, order by recorded creation in filename when clock healthy, tie deterministic suffix; clock anomaly stops rotation until operator confirms ordering. No deletion of active DB. Daily retention operational target, failed daily backup documented, not silent success. Restore test chooses verified backup, copies/restores into new isolated temp DB path, reject path equality or symlink alias to active database and any live target; open separate connection, FK check, integrity_check, compare table counts/known fixtures/status/history/notification invariants; not launch against prod path. Restore production (not performed) is offline authorized maintenance with safety backup and mandatory revoke all restored sessions before API (D-83). NOT RUN. RPO roughly one day on successful schedule; RTO not promised without test. Backup includes hashed secrets and PII, restrict access and no Git. User data synthetic for learning.

## 7. Sequence Diagrams

Нижче шість проєктних сценаріїв; API operation names умовні, не REST routes. `alt` — взаємовиключні гілки; TX begin/commit/rollback — через UoW, а не SQL у API. Для write success response тільки після підтвердженого commit. Unknown commit окрема гілка, без гарантії rollback та blind retry. Для стислості auth lookup показано в кожному захищеному сценарії, Service повторно контролює auth/role/ownership у write transaction. Усі сценарії NOT RUN.

### 7.1. Student Signup — TX-01

```mermaid
sequenceDiagram
    actor S as Student
    participant A as API Layer
    participant V as Auth Service
    participant D as Data Layer / UoW
    participant Q as SQLite
    S->>A: Signup email, password, role Student
    A->>V: Validate typed signup command
    alt Invalid role or fields
        V-->>A: Validation error
        A-->>S: 422 safe response
    else Valid input
        Note over V: Normalize email, hash password, random token and digest
        V->>D: Begin TX-01
        D->>Q: BEGIN IMMEDIATE
        D->>Q: Check normalized email uniqueness
        alt Duplicate email
            D->>Q: ROLLBACK
            V-->>A: Signup conflict
            A-->>S: 409 generic
        else Unique email
            V->>D: Create Account, Profile and Session
            D->>Q: Insert all three linked records
            alt Confirmed insert or transaction failure
                D->>Q: ROLLBACK
                V-->>A: Safe infrastructure failure
                A-->>S: 500
            else All records valid
                D->>Q: COMMIT
                alt Commit confirmed
                    Q-->>D: Committed
                    D-->>V: Persisted result
                    V-->>A: Token once, expiry, Student role
                    A-->>S: 201, role start S02
                else Unknown commit outcome
                    D-->>V: Outcome unknown
                    V-->>A: Safe error, no token
                    A-->>S: 500 COMMIT_OUTCOME_UNKNOWN; scoped recovery, no blind retry
                end
            end
        end
    end
```

FR-01/02/05, AC-10.1–03, LR1-AC-02/03, D-47/64. Profile full_name/group null, optional contact null, lists []; Account+Profile+Session atomic; no invented values. CLI roles public forbidden, transport precedence api-contract §5, NOT RUN.

### 7.2. Company Signup — TX-02

```mermaid
sequenceDiagram
    actor C as Company Representative
    participant A as API Layer
    participant V as Auth Service
    participant D as Data Layer / UoW
    participant Q as SQLite
    C->>A: Signup email, password, role, Company Name
    A->>V: Typed signup command
    alt Invalid name or role or payload
        V-->>A: Validation error
        A-->>C: 422
    else Valid input
        Note over V: Normalize email and name, Argon2id, token digest
        V->>D: Begin TX-02
        D->>Q: BEGIN IMMEDIATE
        D->>Q: Check global normalized email
        alt Duplicate email
            D->>Q: ROLLBACK
            V-->>A: Signup conflict
            A-->>C: 409 generic
        else Email free
            V->>D: Insert Account, Company owner link, Session
            D->>Q: Insert all records, FK and unique checks
            alt Confirmed write failure
                D->>Q: ROLLBACK
                V-->>A: Infrastructure error
                A-->>C: 500, no partial records
            else Writes complete
                D->>Q: COMMIT
                alt Commit confirmed
                    D-->>V: Committed account and company IDs
                    V-->>A: Token once, expiry, company role
                    A-->>C: 201, role start S08
                else Unknown commit outcome
                    D-->>V: Outcome unknown
                    V-->>A: Safe error, no token
                    A-->>C: 500 COMMIT_OUTCOME_UNKNOWN; scoped recovery
                end
            end
        end
    end
```

FR-01/02, AC-10.1–03, LR1-AC-01/02, D-04–07/41/64, CH-03/23. Same Company Name allowed; representative_id server generated from Account. No invite/verification or admin UI. 

### 7.3. Application create / Submit existing Draft — TX-03 / TX-04

```mermaid
sequenceDiagram
    actor S as Student
    participant A as API Layer
    participant V as Application Service
    participant D as Data Layer / UoW
    participant Q as SQLite
    S->>A: Create Draft or Submitted, or Submit own Draft
    A->>V: Bearer context and typed command
    V->>D: Resolve session, account, Student role
    D->>Q: Read digest and owner context
    alt No valid session or wrong role
        V-->>A: Auth or role error
        A-->>S: 401 or 403
    else Valid Student
        V->>D: Begin TX-03 or TX-04
        D->>Q: BEGIN IMMEDIATE, recheck session and role
        D->>Q: Read Internship, own Draft if applicable, pair records
        alt Missing or inaccessible private resource
            D->>Q: ROLLBACK
            A-->>S: 404
        else Accessible resource
            Note over V: Published, local inclusive deadline, active or Accepted guard; Submit expected Draft
            alt Guard fails or stale expected status
                D->>Q: ROLLBACK
                V-->>A: Business conflict
                A-->>S: 409
            else Guards pass
                alt New record
                    V->>D: Create Draft or Submitted, initial history
                    D->>Q: Insert Application and initial event, generated reference
                else Submit existing Draft
                    V->>D: Conditional transition Draft to Submitted
                    D->>Q: Update same ID, submitted_at once, history
                end
                alt Confirmed domain or infrastructure failure
                    D->>Q: ROLLBACK
                    V-->>A: Confirmed duplicate 409 or technical 500
                    A-->>S: Safe error, no changes
                else Writes complete
                    D->>Q: COMMIT
                    alt Commit confirmed
                        D-->>V: Persisted state
                        V-->>A: Own application projection
                        A-->>S: 201 new or 200 Submit
                    else Unknown commit outcome
                        V-->>A: Unknown outcome, no blind retry
                        A-->>S: 500 COMMIT_OUTCOME_UNKNOWN; scoped recovery
                    end
                end
            end
        end
    end
```

FR-09–12/27, AC-04.2–04/05.1–08, BR-03, GR-02/04/07, D-12/48/62. Pair guard on new record; existing own Draft itself excluded from duplicate check at Submit (unique pair protects other blocking rows). Open/Resume/Cancel no create; Save Existing Draft no-op allowed even expired/Closed, but not Submit. Initial event previous=null (not fake Draft→Submitted). Close first → Submit 409; Submit first → already submitted unaffected by later Close. Partial index conflict confirmed 409.

### 7.4. Moderator review — I03/I04, TX-06/TX-07

```mermaid
sequenceDiagram
    actor M as Moderator
    participant A as API Layer
    participant V as Internship Service
    participant D as Data Layer / UoW
    participant Q as SQLite
    M->>A: Read Pending Review queue
    A->>V: Authenticate Moderator
    V->>D: Scoped review query
    D->>Q: Read Pending Review and review_revision
    D-->>V: Review representation, no candidates
    V-->>A: Review projection
    A-->>M: Internship and current revision
    Note over M,Q: Another Moderator may Reject, Company edits and resubmits, revision increments
    M->>A: Approve or Reject with observed review_revision
    A->>V: Auth role then validate revision and command
    Note over A,V: invalid revision or body 422 before lookup; auth/role first
    V->>D: Begin TX-06 or TX-07
    D->>Q: BEGIN IMMEDIATE, validate session and role
    D->>Q: Check history cycle ordinal, current status/revision
    alt Invalid session or wrong role
        D->>Q: ROLLBACK
        A-->>M: 401 or 403
    else Stale state or revision for known allowed review
        D->>Q: ROLLBACK
        V-->>A: Conflict without candidate data
        A-->>M: 409 STALE_REVIEW (known cycle only)
    else Resource missing or unknown cycle
        D->>Q: ROLLBACK
        A-->>M: 404 NOT_FOUND (missing/unknown cycle)
    else Pending Review and matching revision
        alt Approve
            V->>D: Conditional update to Published and append history
            D->>Q: Write status, updated_at and history
        else Reject
            V->>D: Conditional Rejected, snapshot, comment and history
            D->>Q: Persist all changes together
        end
        alt Confirmed failure
            D->>Q: ROLLBACK
            A-->>M: Safe failure
        else Writes complete
            D->>Q: COMMIT
            alt Commit confirmed
                V-->>A: Allowed result only
                A-->>M: 200
            else Unknown outcome
                V-->>A: No blind retry
                A-->>M: 500 COMMIT_OUTCOME_UNKNOWN; scoped recovery
            end
        end
    end
```

FR-17/19/27, AC-07.3–05/07.8/07.11–14, D-50/59/61, CH-20. Send I01/I02 from Company owns, validates complete fields, actual saved change for Rejected, increments review_revision exactly once in TX; no edits while Pending. Approve/Reject compare observed revision and status within same transaction; missing/invalid revision 422 subject to precedence; mismatched known permitted review 409. For nonexistent/unknown or never-reviewed cycle return 404; only actual stale cycle 409 per D-81; do not leak non-Pending business fields. Reject optional reason <=500 and no stale overwrite. Cancel no writes.

### 7.5. Accepted with expected_status and notification — TX-05/TX-08

```mermaid
sequenceDiagram
    actor C as Company Representative
    participant A as API Layer
    participant V as Application Service
    participant D as Data Layer / UoW
    participant Q as SQLite
    C->>A: Accept by Application reference, expected_status Interview
    A->>V: Auth context and typed status command
    V->>D: Begin TX-05 with TX-08 included
    D->>Q: BEGIN IMMEDIATE
    D->>Q: Check session, role, own company and application
    alt Invalid auth, role, ownership or hidden Draft
        D->>Q: ROLLBACK
        A-->>C: 401, 403 or 404
    else Allowed context
        D->>Q: Read actual Application status
        alt Expected status differs or transition not allowed
            D->>Q: ROLLBACK
            V-->>A: Domain conflict
            A-->>C: 409, no mutation
        else Interview and expected status match
            V->>D: Conditional status Accepted, event time
            D->>Q: Update Application and append history
            D->>Q: Insert unique unread Accepted Notification
            alt Confirmed failure at any write
                D->>Q: ROLLBACK
                V-->>A: Safe infrastructure error
                A-->>C: 500, no partial history or notification
            else Writes complete
                D->>Q: COMMIT
                alt Commit confirmed
                    V-->>A: Candidate projection with 7 fields
                    A-->>C: 200
                else Unknown outcome
                    V-->>A: Unknown outcome, no blind retry
                    A-->>C: 500 COMMIT_OUTCOME_UNKNOWN; scoped recovery
                end
            end
        end
    end
```

FR-22/23/27, AC-08.2/03/08, D-10/40/62. Places informational; Closed Internship does not block existing submitted workflow. Student Withdraw may win instead: one terminal status, one history event, notification exists only if Accepted. Company response must not include notification, audit internals or private fields. Student separately reads own notification and explicitly marks read; GET has no side effect.

### 7.6. AI recommendations — ЛР4

```mermaid
sequenceDiagram
    actor S as Student
    participant A as API Layer
    participant V as Recommendation Service
    participant D as Data Layer / read UoW
    participant Q as SQLite
    participant X as AI Adapter
    participant L as External AI provider
    S->>A: Recommendation request, warning about contacts
    A->>V: Auth context and text
    V->>D: Read session, role, own allowed profile and Published practices before deadline
    D->>Q: Short read transaction, allowed fields only
    alt Invalid session or role
        D->>Q: End read transaction
        V-->>A: 401 or 403
        A-->>S: Safe refusal
    else Authorized Student
        D-->>V: Skills, interests, allowed Published data before deadline
        D->>Q: End read transaction, close connection
        alt Invalid or blank text
            V-->>A: 422
            A-->>S: Validation error
        else Valid input
            Note over V: Allowlist, mask recognizable contacts, no raw PII logs
            V->>X: Sanitized DTO, no session or DB access
            X->>L: Provider call with bounded timeout
            alt Provider unavailable or timed out
                L-->>X: Failure
                X-->>V: Provider unavailable
                V-->>A: 503 and catalogue fallback semantics
                A-->>S: Recommendations unavailable
            else Provider returns untrusted data
                L-->>X: Recommendation data only
                X-->>V: Typed result or invalid result
                V->>D: Recheck referenced Published practices and deadline, read only
                D->>Q: Scoped current catalogue read, then close
                alt Invalid provider result
                    V-->>A: Safe provider failure, no unsafe results
                    A-->>S: Error semantics to settle in API / LR4
                else Valid empty recommendations
                    V-->>A: Empty list and catalogue fallback
                    A-->>S: 200, empty state
                else Valid recommendations
                    V-->>A: Allowed fields and indicative score, disclaimer
                    A-->>S: 200, manual navigation to practice
                end
            end
        end
    end
    Note over V,Q: No write transaction, no automatic Application or selection action
```

FR-24–26, AC-09.1–10, BR-09, NFR-06, LR1-NFR-04. Provider result is untrusted; validate format, permitted IDs, score 0..1, no invented practice/automatic action, malformed provider result handled as safe provider failure (exact classification at API/ЛР4); empty valid result differs from failure. Sanitization covers prompt, skills/interests and allowed external payload text; no mentor/contact or account fields. Cannot guarantee all PII detection, synthetic test data only; actual provider/model deferred. No LLM dependency for core, no lock during network call.

## 8. ADR — нормативні архітектурні рішення

### ADR-001 — Вибір модульного моноліту та багаторівневої архітектури

**Статус:** APPROVED architectural direction (D-29, етап 6); detailed module tree DESIGN, human review pending.  
**Контекст:** команда виконує 4 лабораторні роботи; 27 FR, ролі, state machines, audit, sessions та advisory AI. ЛР2–3 мають працювати без LLM. Один репозиторій, Swagger UI, простий локальний запуск.  
**Проблема:** забезпечити зрозумілу відповідальність, тестованість і єдині guards без надмірної інфраструктури.  
**Критерії:** збереження scope, простота запуску/навчання, атомарність, RBAC, можливість unit/integration тестів, незалежність AI, потенціал еволюції.

| Альтернатива | Переваги | Недоліки / рішення |
|---|---|---|
| Нерозділений моноліт (SQL і business logic у routes) | Мінімум файлів, швидкий старт | Розпорошені guards, складно тестувати без HTTP, ризик inconsistent transitions; відхилено |
| Модульний моноліт API/Service/Data | Єдині правила в Service, простий process/deploy, один UoW, незалежні тести | Потрібні дисципліна залежностей і typed projection; обрано |
| Мікросервіси | Незалежне масштабування компонентів | Мережеві відмови, distributed transaction/identity, складність deployment/observability; для навчального scope не обґрунтовано |

**Рішення:** API → Service → Data, shared domain helpers, single app and SQLite; CLI invokes shared auth service; isolated AI adapter through recommendation service (no writes), Backup CLI via Data, no distributed services. §2–4 і §7 — realization map.  
**Аргументація:** state transitions and notifications can commit together; core business decisions not dependent on transport or provider, tests replace clock/repository/adapter, team can implement incrementally.  
**Позитивні наслідки:** єдиний контроль role/ownership, testability, simple startup, low ops burden, clear extension point.  
**Негативні наслідки:** one deployment failure affects whole app, no independent scaling; service layer must stay modular, avoid cyclic imports and giant shared helper; actual UI still separate.  
**Пов’язані вимоги:** FR-01–27, BR-07/09, GR-01/04, NFR-01–07, LR1-NFR-01/02/04, D-29, D-61/62/64.  
**Перегляд:** verified load/availability beyond one process, distinct deployment/security constraints, requirements change; only after measurements and new ADR, not speculative split. No benchmark, author, date or sign-off invented.

### ADR-002 — SQLite та стратегія забезпечення цілісності даних

**Статус:** APPROVED choice SQLite + sqlite3 (делегований вибір етапу 6); RESTRICT and generated reference selected in design, runtime/parameters DESIGN and NOT RUN, unresolved clock/LWW/unknown commit explicitly open.  
**Контекст:** agreed nine tables, 68 fields, JSON TEXT, 74 transition combinations, 1000 internships/1000 students/5000 applications/10 concurrent clients, daily backup. Local learning, no production high availability requirement.  
**Проблема:** enforce unique active/Accepted pair, global normalized email, ownership, stale revision, atomic history/notification and backup without unnecessary DB infrastructure.  
**Критерії:** relational integrity, atomic multi-table writes, concurrency guarantees, transparent transaction control, reproducible setup, availability of required features, performance NFR-01, maintenance.

| Альтернатива | Переваги | Недоліки / висновок |
|---|---|---|
| JSON file storage | Easy inspect, no server | Manual locking/index/FK/transaction/recovery, no reliable concurrent invariant; reject |
| SQLite | Built-in DB file, ACID, FK/partial UNIQUE, generated/JSON, Backup API | One writer, busy/locked, local filesystem, migrations and version caveats; chosen |
| PostgreSQL | Multi-writer MVCC, richer indexes/constraints, server-grade scaling | Separate server/config/backup/network, more learning overhead; future candidate if measured need |
| Direct sqlite3 | Stdlib, explicit BEGIN IMMEDIATE, PRAGMA, rowcount, backup, parameterized queries | Manual SQL/typed mapping/migrations, more discipline for repo tests; chosen |
| SQLAlchemy Core/ORM | Engine/session abstractions, mappings and migration ecosystem | Does not remove SQLite limitations; explicit SQLite-specific transaction/index handling still required; extra dependency and session learning cost. Useful if schema complexity/DB portability grows; not necessary now |
| Deferred write TX only | Low initial locking | Read→write upgrade race/BUSY, check/write gap unless carefully designed; rejected for critical writes |
| BEGIN IMMEDIATE + conditional updates + constraints | Serialize current guards and write, conflict at DB boundary, protects stale actions | Writer contention, bounded wait and rollback; chosen together, not substitutes |

**Рішення:** nine tables per §5, INTEGER PK (history AUTOINCREMENT), generated VIRTUAL reference with UNIQUE, FK RESTRICT ON DELETE/UPDATE and enforcement per connection, JSON validation, partial UNIQUE pair, explicit UoW, expected_status/review_revision, short transactions, safe error classification. Runtime capability baseline 3.38.0; choose patched version; WAL conditional on fixed build or DELETE fallback. SQLite Backup API daily + last seven. sqlite3 sufficient for parameterized statements, joins, constraints, explicit transaction and Backup API; no ORM added.  
**Аргументація:** UoW and constraints together keep state/history/notification atomic and preserve business invariants. Service checks permissions and state, DB enforces relational safety; no MAX+1. Avoid schema mutation until migration design in ЛР2.  
**Позитивні наслідки:** reproducible local startup, minimal dependencies, direct visibility of locking and SQL, easy isolated file fixtures and restore.  
**Негативні наслідки:** one writer; scans on JSON/text; no distributed deployment; version/PRAGMA and WAL caveats; manual SQL mapping/migrations; conditional changes/unknown commits still require explicit recovery; no guarantee NFR-01 until tests.  
**Пов’язані вимоги:** BR-03/07/08, GR-02/04/07, NFR-01/02/05/06/07, LR1-NFR-01/02/03, LR1-D-25/34/43/45/55/58/61/62/64/65/66 and §8 requirements new decisions.  
**Перегляд:** failure under agreed workload after query/lock/index tuning, concurrent writer scale, multi-host or HA requirement; consider PostgreSQL and SQLAlchemy via new ADR, preserving application contract. No benchmark or independent approval claimed.

## 9. План тестування архітектури (NOT RUN)

| Рівень / група | Setup та сценарії | Очікувано / доказ |
|---|---|---|
| Unit business rules | Pure domain tests: 49 + 25 parameterized cells, every allowed role, expected_status/revision, repeated/terminal, deadline/Closed, normalization and PATCH | Рівно 9+5 переходів; заборонені 409 за валідного контексту; no-op 200, empty 422 |
| Unit clock/security | Inject fake UTC, monotonic, Europe/Kyiv DST, session expiry exactly, backward jump; hash/digest/secret policy | Actual UTC retained, deadline inclusive, expired/revoked rejected; D-82 fail-closed/recovery policy approved; separate runtime test |
| Repository integration | Real temporary file SQLite, actual capability/version checks, FK on each connection, unique email/pair/reference, JSON malformed/shape, generated reference boundary 1/999999/1000000 | No orphan; constraints enforced; no raw password/token, no MAX+1; inspect schema with table_xinfo |
| API integration | FastAPI test client, synthetic accounts of all roles, ownership tests, candidate row exact seven, no moderator access, auth and generic errors, no hidden GET writes | 401/403/404/409/422/500/503 per requirements; safe messages; UI verification separate |
| Transaction failures | Fault injection between all linked writes, e.g. Account→Profile/Company→Session, event→notification, snapshot→history | TX-01–10 rollback for confirmed failure; no partial writes, token only after commit; unknown commit not claimed rollback |
| Concurrency | Two independent file DB connections/process threads, barrier synchronized; duplicate email/pair, double submit, Accept/Withdraw, Approve/Reject, Close/Submit | One winner per guard; loser business 409 if state conflict, lock exhaustion separate 500, no fake conflict |
| Stale state | Moderator revision1→Reject→Resubmit revision2; stale Reject Under Review after Interview; repeated transition | 409 with unchanged fields/times/history, exact expected guards |
| PATCH | Parameterize omission/null/blank/[]/unknown/system fields/mixed invalid, resultant profile, incomplete internship, same normalized values; two simultaneous edits | Atomicity, no-op invariance; LWW D-79; тести NOT RUN |
| Privacy | Inspect all projection keys and logs, role/ownership fixtures, email/phone absent from AI request, raw prompt not logged | Exactly 7 company fields, no candidate data for Moderator, no secret hashes/tokens, safe synthetic fixtures |
| Backup/restore | 8 successful runs + failure; restore to distinct temp DB, FK/integrity and known data compare | 7 latest verified backups, no overwrite active DB; failures preserve previous copies |
| Performance | Agreed NFR-01 profile §6.3, EXPLAIN QUERY PLAN, warmup, latency stats, errors, KDF separate, lock counters | All successful control ops <1000 ms; record environment; do not hide slow/failing requests |
| AI stub (ЛР4) | replace adapter via dependency injection, synthetic success/empty/unavailable/invalid IDs/score/contact in prompt and lists | No real LLM call, sanitized allowlist, read-only core, 503/fallback, no data/status modifications |
| Reproducibility | clean environment startup, pinned dependency set, test database paths, git secret scan | LR1-NFR-01–04; no claim actual repo checked |

Fixtures: synthetic users (Student A/B, company A/B, moderator A/B, technical admin), representative/account relation, all Internship/Application statuses from valid setup, duplicates terminal history, partial Draft, expired Published, Closed, equal timestamps, accepted unread/read. No real personal data. Per-test `tmp_path` or isolated seeded DB; reject production DB path explicitly, no in-memory separate-connection pitfall for concurrent tests (file DB required). Fixture factory and clock allow reproducible deadline at local midnight/DST; independent connections each enforce FK. Fault injection in repository/UoW test doubles for controlled rollback; true concurrency on real SQLite, not mocked. Source tests refer to requirements DT/PT/TX/CT/NT/AT/CLK/FK/ERR; full future traceability later. UI requirements need separate M/P/I verification; Swagger not proof of UI. All NOT RUN.

## 10. Architecture Risk Register

Імовірність/вплив — якісна проєктна оцінка, не виміряні показники.

| ID | Причина / ризик | Наслідок | Імовірність / вплив | Зменшення | Залишковий ризик / зв’язок |
|---|---|---|---|---|---|
| AR-01 | SQLite single writer, contention | timeout, latency | Medium / High | короткі TX, bounded wait, pre-write retry, conditional guards | bursts remain; NFR-01/05, D-55/58 |
| AR-02 | JSON membership/text substring scan | catalog latency at scale | Medium / Medium | restrict Published, indexes, exact normalized search, EXPLAIN, benchmark | large scale may need new index/schema ADR; FR-07/NFR-01 |
| AR-03 | duplicate signup 409 vs 201 | account enumeration | High / Medium | generic messages, no PII, no DNS, dummy login verify proposal | HTTP result still reveals existence; D-38/NFR-06 |
| AR-04 | moderator stale 409 vs private 404 | existence probing | Medium / High | narrow review projection, no candidate data, non-disclosing guard order | known-cycle policy D-81; residual probing; api-contract §5.3 |
| AR-05 | clock regression, restart, DST | expiry extended, deadline incorrect, display order mismatch | Medium / High | actual UTC, history ID, monotonic elapsed, server clock sync, fail-safe proposal | restart cannot detect all; D-65/DEF-08, GR-02/NFR-02/07 |
| AR-06 | unknown commit result | duplicate or misleading retry | Low / High | no blind retry, atomic transactions, reconcile persisted state | exact API recovery unresolved DEF-09, E-20/NFR-05 |
| AR-07 | free text contains contacts, malicious/untrusted AI output | privacy leak or invalid advice | Medium / High | allowlist, warning, mask, synthetic only, result validation, adapter no writes | no perfect PII recognition; D-63, FR-24–26, NFR-06 |
| AR-08 | self-registration without employer verification | impersonation | Medium / High | synthetic data scope, ID-based ownership, no false claim of verification | real deployment unsuitable without policy; D-41, NFR-06 |
| AR-09 | teacher adaptations unconfirmed | assessment mismatch | Medium / Medium | document deviations, ask for approval before evaluation | approval not evidence; OQ-20 |
| AR-10 | UI verification deferred, Swagger-only | cannot prove full AC UI behavior | High / Medium | retain UI criteria and planned separate tests | accessibility/breakpoints OQ-17; AC-02–10 |
| AR-11 | stale profile/Internship PATCH | lost update on same field | Medium / Medium | read-merge-write inside TX, proposed LWW per field; consider ETag/version | no generic version agreed; OQ-29 |
| AR-12 | vulnerable SQLite WAL build or incompatible features | corruption or startup failure | Medium / High | patched release or DELETE fallback, capability preflight, backup | verify actual runtime, NFR-05, ADR-002 |
| AR-13 | backups/DB/log contain secrets and PII | disclosure, restoration of revoked sessions | Medium / High | OS ACL, no Git, protected copies, separate restore, mandatory session revoke on promotion D-83 | restore execution tests pending, NFR-02/05/06 |
| AR-14 | KDF CPU/memory at concurrency | login latency/memory pressure | Medium / Medium | parameter benchmark, bounded worker resources outside TX | actual hardware unknown; NFR-01/02 D-58 |

## 11. Залишкові питання та Gate Verdict (v0.2)

Погоджені S12 уточнення відображено у requirements §6.11/8.10 та API contract §5–8. D-79 LWW, D-80 commit recovery, D-81 known-cycle privacy, D-82 clock fail-closed/revoke, D-83 backup promotion/retention, D-84 read freshness; D-85–88 зовнішні проєктні механізми. §5.1 ER і два ADR незмінні; 9 tables/68 fields. Зовнішні REST operations / schema names — `api-contract.md` §2–4; CLI та внутрішні механізми не endpoints. Для staged validation API Layer планує raw Request/dependency auth, Service scoped authorization, explicit Pydantic validation, safe mapping (API §5). Не переміщувати business rules до API та не використовувати SQL в API Layer. Service не залежить від HTTP; Data не визначає role rights. Перед write повторна scoped/state/session перевірка в UoW. Company send/close expected_status; Moderator review_revision and existing history ordinal; Application expected_status. No universal PATCH status. Invalid provider payload → AI 503, stale recommendations filtered; no core dependency. TX-01–10 збережено, Login session insert окрема коротка TX; Save Existing Draft no-op read/guard.

| Питання | Статус |
|---|---|
| OQ-21 | SQLite min 3.38.0, generated reference/RESTRICT DESIGN; actual runtime preflight NOT RUN. Користувач повідомив про ізольовану перевірку SQLite 3.46.1 для 4 ID; не перевірка комп’ютерів учасників. |
| OQ-22/24 | API validation policy DESIGN; email/KDF/timeout/retry runtime and benchmark pending |
| OQ-23 | Known-cycle policy APPROVED, residual probing risk; snapshot comparison approved |
| OQ-25 | Clock policy APPROVED, tolerance DESIGN, restart limitation; tests pending |
| OQ-26 | Unknown commit APPROVED, API transport/precedence DESIGN; DEF-09 fixed in specification |
| OQ-27 | API contract drafted, naming/projections DESIGN; read freshness approved, strict UI realtime not demonstrated |
| OQ-28 | Backup promotion/retention APPROVED; actual scheduler/restore tests NOT RUN |
| OQ-29 | Per-field LWW APPROVED, stale form risk |
| OQ-17/18 | UI accessibility/strict realtime and provider/model DEFERRED |
| OQ-19/20 | HUMAN REVIEW NOT VERIFIED / teacher adaptation OPEN |

**Gate етапу 7 (історичний):** READY FOR TRACEABILITY DRAFT / CONDITIONAL FINALIZATION. Актуальний Gate — §15 architecture та requirements §16.5. API/Architecture/Requirements узгоджені на рівні проєкту; execution tests NOT RUN, human review PENDING, no Git actions. Ризики §10 залишаються, DEF-08/09/10 FIXED IN SPECIFICATION щодо погоджених політик, не реалізації.

## 12. Перевірка узгодженості артефактів

| Перевірка | Результат / конкретний доказ |
|---|---|
| FR → components | 27/27 у §4.5, ідентифікатори збігаються з requirements §3 (машинна звірка); для FR-24–26 фаза ЛР4 |
| ER | 9/9 сутностей, 68/68 атрибутів і SQLite storage types, 9 PK, 9 FK, 5 UK (машинне зіставлення §5.1 з таблицями requirements §6.1.3–11); FK/role conditions та partial unique §5.2/5.4 аналітично |
| Cardinality | 9 зв'язків ER; 1:0..1 Profile/Company/Notification, histories 1:N (min 1), 1:N інші; conditional exact-one in Service §5.1–2 |
| No cascade, reference | RESTRICT для кожного FK; reference VIRTUAL UNIQUE від ID, без MAX+1; §5.2/5.3; DEF-10 fixed in specification, runtime NOT RUN |
| State guards | 74 клітинки, 14 дозволених переходів; матриці requirements §6.2 не змінено (машинно, порівняно з SRS tables); expected_status/review_revision §6.4, §7.3–5 |
| TX mapping | TX-01–10 у §6.4, history/notification у межах тієї ж TX; sequence §7; аналітична перевірка |
| AI isolation | §3/7.6, adapter no database/write; core independent; provider deferred; аналітично |
| Candidate privacy | рівно 7 полів у requirements §6.1.12 без зміни рядка; §3/4.5/7.5 не додають полів |
| No cyclic component dependencies | Flowchart §3 граф напрямків перевірено на ациклічність; майбутній import graph не існує/не перевірений |
| ADR | 2/2 ADR-001/002 у §8; всі запитані розділи, статуси і trade-offs присутні |
| Requirements preservation | §2–4 v0.5 ідентичні v0.4; 27 FR, 10 US, 79+15 AC, 12 SR, 9 BR, 8 GR; NFR-07 редакційне уточнення, 7+4 NFR збережені. §7/8 requirements 33 CH, 88 D, 27+78 попередніх ID збережено |
| Diagram structure | 9 fenced Mermaid blocks: 2 flowcharts, 1 ER, 6 sequence; перевірено структуру fence, ER fields/relationships, flow DAG, баланс alt/end; Mermaid parser/renderer GitHub не запускався, рендеринг NOT VERIFIED |
| Ризики і рішення | §10/11, requirements §8.10; нові технічні параметри DESIGN або PROPOSED; DEF-08/09/10 fixed in specification after D-82/80/69; remaining runtime risks |
| Evidence | Програмне зіставлення Markdown/DOCX — перевірка артефактів; всі execution tests NOT RUN, human review PENDING; no Git actions |

## 13. Технічні джерела для обґрунтування рішень

Джерела про продукт: `Student_Internship_Manager_SRS_v1.1.docx` (§5, §6, §8.2–8.4), `LR1_Mini_Issue_Tracker_Requirements_Design.docx` (кроки 4–8, §7), `requirements.md` v0.3 / v0.4, D-01–78/CH-01–27, G1–G4 (Input Pack, Decision Log, Screen Map, Screen Contracts, Plan Review) та LR1-INT-03–05. G4 вимагає відрізняти documentary coverage і implementation test. Етап 6 — надані погодження. Технічні джерела не створюють нових бізнес-вимог.

- **T1:** [SQLite Generated Columns](https://www.sqlite.org/gencol.html) — 3.31.0, deterministic scalar expressions, INTEGER PRIMARY KEY reference, UNIQUE та обмеження VIRTUAL/STORED. [SQLite built-in printf](https://sqlite.org/printf.html) — ширина та zero padding, 64-bit integers.
- **T2:** [SQLite Transaction](https://www.sqlite.org/lang_transaction.html) — BEGIN IMMEDIATE, BUSY, commit/rollback.
- **T3:** [Python sqlite3](https://docs.python.org/3/library/sqlite3.html) — explicit transaction control, runtime version, Connection.backup.
- **T4:** [SQLite Foreign Keys](https://www.sqlite.org/foreignkeys.html) — enforcement per connection, RESTRICT vs NO ACTION.
- **T5:** [SQLite Partial Indexes](https://www.sqlite.org/partialindex.html) — partial UNIQUE support 3.8.0.
- **T6:** [SQLite JSON](https://sqlite.org/json1.html) — JSON built-in from 3.38.0; older extension availability.
- **T7:** [SQLite Online Backup API](https://www.sqlite.org/backup.html) — consistency and backup operation.
- **T8:** [SQLite WAL](https://sqlite.org/wal.html) — single writer, concurrency, checkpoint, WAL-reset bug caveat.
- **T9:** [SQLite news, 2026-03-13 release 3.51.3](https://sqlite.org/news.html) — WAL-reset fix, use patched build.
- **T10:** [OWASP Password Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html) — Argon2id minimum baseline.
- **T11:** [argon2-cffi API](https://argon2-cffi.readthedocs.io/en/stable/api.html) — configurable PasswordHasher, salt/hash/KDF parameters.
- **T12:** [email-validator documentation (PyPI)](https://pypi.org/project/email-validator/) — syntax checking and check_deliverability=False.
- **T13:** [SQLite AUTOINCREMENT](https://www.sqlite.org/autoinc.html) — monotonically increasing automatically generated committed ROWID values, no guarantee gaps-free.
- **T14:** [Python secrets](https://docs.python.org/3/library/secrets.html) — secure random bytes / URL-safe token generation.

Джерела перевірено для проєктного обґрунтування; не виконувалося перевірки версії SQLite на комп'ютерах учасників, benchmark, програми або міграцій.

## 14. Синхронізація етапу 7 (v0.2)

- `api-contract.md` §2/4: 26 operations, 24 core + health + AI; FR mapping §9. CLI/technical maintenance not public REST.
- §5.1 ER unchanged; nine diagrams and ADR-001/002 preserved; sequence moderator updated for known cycle, commit failure response clarified. Structural review only, renderer NOT VERIFIED.
- D-79–84 approved via S12; D-85–88 design. Explicit validation §5, recovery §8 of API; DB fields/PK/FK/partial index and TX unchanged.
- All runtime tests, benchmark, actual Swagger/OpenAPI and independent human review NOT RUN / PENDING.

## 15. Синхронізація етапу 8 (v0.3)

FR-20 охоплює catalogue/details, create/submit guard, resume/save no-op і продовження поданого workflow; компоненти internships та applications; API §12, CSV CLOSED-01–08. FR-01/04 обмежують staff provisioning до CLI. COMMIT_OUTCOME_UNKNOWN тільки для write commit, не для API-12/26 або GET; read-only failure 500 INTERNAL_ERROR. Нова бізнес-логіка, таблиці або ADR не вводяться. Матриця [traceability.csv](traceability.csv) підготовлена; runtime tests NOT RUN; HUMAN REVIEW NOT VERIFIED (LR2-Q03). Історичні §11–14 зберігають результати відповідних етапів.

## 16. ЛР4 · технічний тріаж (FR-LR4-T01)

Окреме доповнення до попередніх меж ЛР1. Студентські рекомендації §7.6, їх 503 і приватність не змінюються. API-27 не додає таблиць, прав запису або залежності основних сценаріїв від AI.

```text
API-27 → require_roles → InternshipService.get → read_transaction(query_only)
       → сесія компанії → find_owned → закриття транзакції
       → проєкція title, description → маскування → сервіс тріажу
           disabled → RuleBasedClassifier → Suggestion
           base/mock → CardCatalog.select → ask(Suggestion)
           agent/mock → ask(Finish | ReadCard)
                         ├ finish → Suggestion
                         └ lookup_card → CardCatalog.lookup → ask(Finish)
           очікуваний збій → ті самі правила → Suggestion
       → метадані сервісу → HTTP 200
```

INT-02 реалізує app/ai/schemas.py (Suggestion, CategoryCard), cards.py (валідація каталогу, токени, оцінки й пошук) і rules.py (класифікатор). Алгоритми незалежні, спільна нормалізація. Фіксований шлях data/category_cards.json від кореня checkout. Невалідний JSON, відсутній файл або порушення набору ID зупиняють завантаження. При інтеграції валідувати каталог до обслуговування triage. Не підміняти помилку конфігурації помилкою провайдера.

INT-03 реалізує app/api/triage.py, app/services/triage.py, app/ai/adapter.py, base.py і prompts.py. AppConfig читає SIM_TRIAGE_PROVIDER і SIM_TRIAGE_ALGORITHM. create_app перевіряє каталог і реєструє API-27. У disabled фабрика відсутня. У mock інжектується triage_factory або використовується demo_provider для кожного запиту. TextProvider.generate(prompt: str) → str. MockLLM зберігає prompts тільки в пам’яті екземпляра. На кожен виклик сервіс створює локальні списки та лічильник. TriageRun.raw_valid (None за 0 спроб) є внутрішнім. checked_bytes обмежує сирий UTF-8 до Pydantic. Непередбачені помилки не перетворюються на резервну пораду.

### Агент INT-04

У base порядок визначає код. У agent дію обирає провайдер. У сценарному mock її задає тест через чергу відповідей.

```text
API-27 → сесія → роль → власник → завершити читання SQLite
    ↓
TriageService маскує контакти, створює локальний стан
    ├ disabled → правила, 0 спроб → HTTP 200
    └ agent/mock → agent-v1, контекст, пріоритети, 4 ID без текстів
          ↓
       Execution.ask перевіряє бюджет і реєструє спробу №1
          ↓
       MockLLM обирає дію → checked_bytes → FIRST_ACTION
          ├ Finish → прийняти finish → Suggestion → HTTP 200
          └ ReadCard → прийняти lookup_card → застосунок читає CardCatalog.lookup
                ↓
             Початковий контекст + ID + точний текст картки + лише finish
                ↓
             Execution.ask реєструє спробу №2 і ID переданої картки
                ↓
             MockLLM → checked_bytes → тільки Finish → HTTP 200
На обох кроках очікуваний збій → ті самі правила → HTTP 200 → кінець
```

Перша схема — TypeAdapter з discriminator action. Дозволені ID визначає CardId. Немає циклу, повторного читання або третьої спроби. Execution.ask додатково перевіряє бюджет до generate (base 1, agent 2). Перевищення внутрішнього бюджету означає дефект програми. Повторний lookup у відповіді провайдера відхиляється схемою Finish з invalid_output. При timeout чи unavailable під час другої спроби actions містить лише lookup_card.

Вхід і провайдер живуть в Execution одного запиту. До TriageRun передано результат, режим, версію prompt, прийняті actions, локальні ID та attempts. У кожної спроби є card_ids, raw_valid та latency_ms від початку generate до завершення перевірки, включно зі збоями. provider_calls дорівнює довжині attempts, retrieved_card_ids утворено з фактично переданих ID. Для сумісності raw_valid на самому TriageRun описує останню спробу або None. Schema validity обчислювати за всіма attempts, timeout та unavailable дають false. За нуля спроб N/A. HTTP latency_ms враховує авторизацію і БД, прямий виклик вимірює лише сервіс. Трасування не містить сирих prompt чи токенів. Summary може цитувати ввід, тому для експорту використовувати лише перевірені синтетичні дані.

Пара TRI-03 порівнює base з одним finish без картки агента. Пара TRI-13 перевіряє передачу C-ACCOUNT перед finish. Правило доступу пояснює категорію, наслідки слід перевіряти за описом. Вплив тексту на самостійне рішення LLM у mock не встановлюється. Фінальні чотири записи після freeze.

Обидва тексти та вихід провайдера недовірені. Ніяких облікових даних, SQL, історій, секретів, файлових шляхів чи виконуваних інструментів у порту. ID використовується лише як ключ локального словника. Не логувати приватні тексти. Навчальні ID і мітки належать тільки оцінювачу або тестовій обв’язці.
