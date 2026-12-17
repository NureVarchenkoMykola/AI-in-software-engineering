# AI interaction log — Student Internship Manager

**Дисципліна:** Штучний інтелект у програмній інженерії. **ЛР1:** Вимоги та проєктування з AI-асистентом. **Статус:** фактичні AI-взаємодії, а не незалежне людське рев’ю або тестування застосунку.

Посилання на фактичний AI-чат (share link): **https://chatgpt.com/share/6b0b2d3e-9aa0-83eb-8d8a-ca608d75a04f**. Commit/tag: `lab01-spec`. Для всіх взаємодій використано ChatGPT Plus (режим Auto), лабораторна робота №1 (27–29.11.2026). Поточні файли: [requirements.md](requirements.md), [architecture.md](architecture.md), [api-contract.md](api-contract.md), [traceability.csv](traceability.csv), [lab-01.md](lab-01.md). Історичні редакції, згадані в записах, були результатами відповідних етапів, а не окремими файлами цього ZIP.

## LR1-INT-01 — Аналіз SRS та пошук неоднозначностей

**Дата, модель/режим, учасник:** 27.11.2026, ChatGPT Plus (Auto), Варченко Микола. **Вхід:** SRS v1.1, методичка LR1_Mini_Issue_Tracker_Requirements_Design, Input Pack G1, Decision Log G2, Screen Map/Contracts G3, Plan Review G4. **Мета:** відокремити нормативні вимоги від застарілих похідних матеріалів і пропозицій AI; зберегти 10 US/79 AC, сформувати питання перед формалізацією, не писати код.

**Ключовий зміст запиту:** аналіз методики та вихідної специфікації, виявлення неоднозначностей і запитань до команди. Точний дослівний початковий промпт у наявних файлових артефактах відсутній; цей опис є резюме контексту першої взаємодії, а не реконструйованою цитатою. Наступний фактичний текст користувача (`Вставлений текст.txt`) починається словами «Я ознайомився з результатами проведеного аналізу, перевірив запропоновані рішення та визначив подальший напрям проєктування Student Internship Manager.» і містить відповіді LR1-Q01–28.

**Результат:** виявлено проблеми прив’язки Company Representative до Company, застарілих посилань BR/NFR у G1–G4, семантики Withdrawn/Empty State, повідомлень Accepted, Data/PATCH, повторної модерації, Places, вимірюваності NFR і дефектів G4. Сформовано питання про scope, реєстрацію, авторизацію, стани, дані, технічні рішення, репозиторій та навчальні докази. **Прийнято:** базові SRS вимоги зберегти, не переносити предметні правила Mini Issue Tracker. **Не прийнято автоматично:** нові правила, скорочення вимог, припущення про ролі команди чи погодження викладача. **Перевірка:** аналітичне зіставлення документів, повторне читання SRS, явні відповіді на питання у наступній взаємодії; точні первинні машинні результати тут не відтворюються. **Артефакт:** джерельний аналіз і LR1-Q у чаті; наступний LR1-D-01–29 у requirements §8.1. **Зіставлення з власним аналізом:** результати AI порівняно зі зведеним списком 10 неоднозначностей, сформованим командою на Кроці 1 (lab-01.md §5); усі 10 пунктів підтвердилися, AI додатково підсвітив застарілі посилання BR/NFR у G1–G4 та дефекти G4. **Commit:** не зафіксовано.

## LR1-INT-02 — Погодження рішень

**Дата, модель/режим, учасник:** 27.11.2026, ChatGPT Plus (Auto), Варченко Микола. **Вхід:** відповіді LR1-Q01–28 у фактичному файлі `Вставлений текст.txt`, попередня SRS/методичка/G1–G4 та аналіз. **Ключовий запит:** «Переходимо до другого етапу лабораторної роботи №1 — погодження вимог і формування журналу технічних рішень.» Користувач прямо вказав у LR1-Q01: «Зберігаємо всі 10 User Stories та 79 Acceptance Criteria актуальної SRS v1.1.»

**Мета і результат:** фіксація LR1-D-01–29 та LR1-CH-01–19, повторна перевірка SRS, план G4-корекцій і відкриті технічні LR1-OQ. **Прийнято:** атомарна Company signup + Company Name, один представник на Company, глобально унікальний login email, серверні сесії та CLI, Places informational, повтор статусу 409, фактичні збережені виправлення Rejected, no-op Draft, актуальні кандидатські поля, Accepted notification, strict PATCH, workload і SQLite backup; API/Service/Data Python/FastAPI/SQLite. **Відхилено/уточнено:** JWT без відкликання, capacity limit, запрошення як зайвий scope, snapshot профілю, скорочення AC, автоматичний розподіл роботи. Це розглянуті альтернативи, не вигадані помилки AI. **Перевірка:** зіставлення Q з D/CH, вихідною SRS та дефектами G4; 20 OQ для наступної конкретизації, не вважати їх погодженими до фактичних відповідей. **Артефакт:** requirements §7.1/8.1 (нормативний журнал) та повний запит у чаті. **Обмеження:** додаткові погодження викладача відсутні, SRS v1.2/G1–G4/Figma не змінено, внесок учасників невідомий. **Commit:** не зафіксовано.

---

## Історичні записи етапів 3–7

Нижче об’єднано фактично створені LR1-INT-03–07 без приписування їх результатів поточній перевірці. Ідентифікатори, вихідні версії та тодішні статуси збережено. Подальші погодження D-79–84 не переписують попередню історію.

### LR1-INT-03 — запис для docs/ai-log.md

**Дата, модель/режим, учасник:** 27.11.2026, ChatGPT Plus (Auto), Варченко Микола. **Вхід:** сім вихідних DOCX, відповіді LR1-Q01–28 і LR1-OQ01–20, попередній LR1 Decision Log. **Мета:** формалізувати FR, зберегти 10 US/79 AC/7 NFR, доповнити погодженими рішеннями, не створювати код/ER/API. **Ключовий запит:** «Підготуй повноцінну першу редакцію функціональної частини документа docs/requirements.md … Збережи всі 79 вихідних Acceptance Criteria …» (повний текст — фактичний чат).

**Отримано:** requirements.md, 27 FR, 10 US, 79 базових та 15 додаткових AC, 7 базових і 4 навчальних NFR, LR1-D-01–46, план корекції F/DEF. **Прийняте користувачем:** уточнення OQ-01–16 та P-01–07; SRS priority, normalized email/list, opaque sessions, CLI, 409 duplicate з залишковим ризиком, initial audit, atomic notification, performance protocol, backup. **Відкладене:** OQ-17–20; технічні механізми наступного етапу. **Відхилені альтернативи:** див. §8.4; не видавати варіанти обговорення за помилки AI.

**Спосіб перевірки:** програмно витягнуто текст SRS DOCX, перевірено унікальність ідентифікаторів і наявність усіх 79 дослівних AC у вихідному Markdown (виняток — сторонній заголовок AC-10.5); усі SR/AC мають FR-посилання; семантику перевірено аналітично, людське рев’ю не проведено. **Артефакт:** docs/requirements.md (локальний файл для завантаження; ще не додано в Git). **Обмеження:** не виконано тести, не оновлено SRS/Figma/G1–G4, не перевірено репозиторій; внесок учасників не вигадано. **Наступний крок:** Data Contract, повні state matrices, PATCH, атомарність; людська перевірка та фіксація фактичних змін.

---

### LR1-INT-04 — формалізація технічного контракту

**Дата, модель/режим, учасник:** 28.11.2026, ChatGPT Plus (Auto), Запорожець Олександр. **Джерела:** SRS v1.1; LR1 методичка, G1–G4, requirements.md v0.1, LR1-D-01–46, LR1-CH-01–19, LR1-INT-03; запит етапу 4 (Вставлений текст(2).txt, §1–13).

#### Мета і запит

Після погодження функціональної частини сформувати єдиний Data Contract, 7×7 і 5×5 матриці, RBAC, PATCH, атомарність, audit/notification, результати й помилки, не створюючи програмний код, SQL, ER/Architecture чи повний API Contract. Ключовий фрагмент запиту: «Не скорочуй наявний requirements.md та не видаляй нормативних вимог». Повний промпт зберігається у фактичній розмові.

#### Отриманий результат

Створено requirements.md v0.2 шляхом доповнення §6 та актуалізації журналу, не перестворення вимог з пам’яті. Збережено 27 FR, 10 US, 79 базових + 15 додаткових AC, 7 NFR + 4 навчальні NFR, 46 попередніх D, 19 CH. Додано LR1-D-47–54 (явно погоджені сумісні уточнення) і D-55–60 (PROPOSED), 9 логічних сутностей, 49+25 клітинок матриць, 14 дозволених переходів, 14 PATCH сценаріїв, 6 race scenarios, каталог помилок. Самостійних нових AC не додано.

#### Критична оцінка та альтернативи

Користувач підтвердив, що попередня функціональна частина пройшла AI/програмну звірку, не незалежне рев’ю. Нові погоджені уточнення: атомарний Student Profile із Signup без додаткового Apply guard, reference від ID, UTC/Europe/Kyiv, required Stack при Send, snapshot після Reject, 200 no-op PATCH проти 409 repeat status, явна мутаційна дія notification замість GET, contextual Internship access, 409 за неповний persisted Draft при Send. Альтернативи JSON списків/child tables, generated vs stored reference, BEGIN IMMEDIATE vs deferred retry, blank→null, 500 для DB failure — варіанти AI, не погоджені автоматично. Ризики: account enumeration, moderator stale command probing, UI scope, technical DB failures not business 409. Питання LR1-OQ-17–28 залишено явно.

#### Перевірка результату

Програмно порівняно §2–5 v0.1/v0.2, базові AC з DOCX (DEF-G4-16), ID, LR1-CH, матриці з точними переходами і 7-field whitelist. Семантику PATCH, транзакцій і privacy перевірено аналітично. Жодних виконаних pytest/API/UI tests, commits або незалежного рев’ю не заявлено. Точні докази в §9.1 requirements.md.

#### Обмеження / наступний крок

SRS v1.2, G1–G4 та Figma не змінювались; репозиторій не перевірявся/не оновлювався. Технічні рекомендації D-55–60 очікують підтвердження; потрібне незалежне перехресне рев’ю. Далі Architecture/ADR, остаточна ER, API Contract, traceability.csv, звіт та Git-фіксація. Зведений індивідуальний аналіз до AI враховано при формуванні LR1-D; внесок учасників зафіксовано в lab-01.md. Повний чат/посилання або експорт додати як доказ; не вигадувати посилання, дату, commit чи автора.

---

### LR1-INT-05 — критичне рев’ю вимог

**Дата, модель/режим, учасник:** 28.11.2026, ChatGPT Plus (Auto), Запорожець Олександр.

#### Вхідні матеріали та запит
SRS v1.1, методичка ЛР1, requirements.md v0.1/v0.2, LR1-D/CH, G1–G4, LR1-INT-03/04, S10 (`Вставлений текст(3).txt`). Користувач надав сім зауважень R-01–07, погодив D-55–60 з уточненнями, прямо погодив review_revision, expected_status та автоматичну сесію Signup. Запит: незалежний за підходом критичний AI-аудит, не людське рев’ю, мінімальні виправлення, v0.3, без коду/Architecture/API.

#### Результат та критична оцінка
Підтверджено R-01/02 (stale guards), R-03 (privacy gap), R-04 (latency budget), R-06 (Signup session), R-07 (застарілі посилання). R-05 не є дефектом за погодженою семантикою Location. Додатково виявлено неповний перелік полів пошуку, штучний clock clamping/нерівність read_at, суперечливу гарантію rollback при unknown commit та неявний захист від каскадного видалення. Детальні джерела, контрприклади, виправлення, тестові наміри та статуси — requirements.md §12.2. Не заявлено про фактичні програмні дефекти чи вимірювання.

Прийнято прямо погоджені D-55–60; нові D-61–66, CH-20–23. D-63 — SOURCE privacy + PROPOSED заходи (ЛР4), D-65/D-66 — частково погоджені інваріанти й відкриті фізичні механізми. Не прийнято фіксований timeout 1000 мс, штучне коригування UTC, додаткові кандидатські поля, нові переходи та вигадану Location. Відкрите не видається за APPROVED.

#### Програмна перевірка тексту
Звірено 27 FR, 10 US, 79 базових AC з DOCX (з нормалізацією пробілів та попередньою редакційною корекцією AC-10.5), 15 LR1-AC, 7+4 NFR, 66 D, 23 CH; усі старі ID збережені, унікальні. §2.1–2.3, §4.2 і §5 дослівно збережено. FR↔AC пари рівні. 49+25 клітинок і 9+5 дозволених пар рівні v0.2 та таблицям SRS. 9 сутностей, 68 полів; whitelist 7. Це звірка файлів, не execution tests. Усі програмні тести NOT RUN.

#### Обмеження та наступний крок
6 дефектів FIXED IN SPECIFICATION, 3 NEEDS DECISION, 1 DEFERRED. Gate: READY FOR ARCHITECTURE DRAFT, conditional for API. Людське перехресне рев’ю PENDING, checklist §12.5. Не змінено SRS v1.2/G1–G4/Figma/Git; код, ER/SQL/Architecture/API не створено. Посилання на розмову/commit і фактичний внесок додати лише за доказами.

---

### LR1-INT-06 — проєктування архітектури

**Дата, модель/режим, учасник:** 28.11.2026, ChatGPT Plus (Auto), Максименко Марко.

#### Вхідні матеріали й фактичний запит

SRS v1.1, методичка ЛР1, requirements.md v0.3, D-01–66/CH-01–23, Review/Defect Log, G1–G4, попередні записи AI-взаємодії та S11 (`Вставлений текст(4).txt`). Користувач погодив напрям API/Service/Data, 9 сутностей і 68 полів, INTEGER PRIMARY KEY, RESTRICT/NO ACTION, монотонні ID історії та фактичний UTC, серверні сесії/Argon2id, транзакційні guards, daily backup/7 і normalized snapshot comparison; делегував вибір sqlite3 vs SQLAlchemy та generated reference за умовою сумісності. Попросив створити architecture.md, 9 Mermaid diagrams, 2 ADR, FR→components, актуалізований requirements.md v0.4, не створюючи код, SQL migrations, API Contract чи traceability.csv.

#### Отриманий результат та критичний аналіз

Підготовлено `docs/architecture.md` v0.1: контекст і межі довіри, модулі API/Service/Data, 27 рядків трасування FR, ER 9/68, фізичні обмеження та індекси, шість sequence diagrams, технічні рішення, ADR-001/002, план тестування, 14 архітектурних ризиків. Оновлено requirements.md до v0.4 на основі v0.3, без скорочення нормативної бази; D-67–78 і CH-24–27 додано, попередні ID збережено.

Альтернативи оцінено за простотою, цілісністю, тестованістю та обмеженнями навчального scope: прямий sqlite3 замість SQLAlchemy (ORM не усуває one-writer limit), SQLite замість JSON-файлів/окремого PostgreSQL server, модульний моноліт замість нерозділених route handlers/мікросервісів. Обрано VIRTUAL generated reference `printf('APP-%06d', id)` з UNIQUE від INTEGER PK, без MAX+1. Офіційні джерела SQLite підтверджують generated columns від 3.31.0 та JSON built-in від 3.38.0; фактичний runtime потрібно перевірити. Виявлено додаткове обмеження WAL: увімкнення лише у виправленій збірці щодо WAL-reset bug (3.51.3 або виправлені backport builds), інакше проєктний DELETE fallback. Офіційні технічні посилання наведено в architecture.md §13. Не заявлено про виконання прикладних тестів або вимірювання.

Погоджено RESTRICT, committed history ID order і normalized snapshot case/order. Визначено стартові KDF та bounded retry parameters як DESIGN, не виміряні гарантії. Clock regression recovery, session revocation при restore, паралельний PATCH per-field LWW vs optimistic concurrency — PROPOSED, потребують погодження; не додано нових бізнес-полів або функцій. DEF-10 — FIXED IN SPECIFICATION, DEF-08 частково виправлено (order/actual UTC погоджено, expiry/clock policy відкриті), DEF-09 — NEEDS DECISION до API. NFR-01 не послаблено. Snapshot comparison і правила PATCH не дублюються як альтернативні бізнес-контракти.

#### Перевірка текстових артефактів

Машинно звірено v0.4 з v0.3: розділи §2–4 дослівно ідентичні; 27 FR, 10 US, 79 базових і 15 LR1-AC, 7 базових і 4 навчальні NFR; 78 D, 27 CH, усі попередні ID присутні та унікальні. 79 базових AC зіставлено з DOCX SRS після нормалізації пробілів і раніше погодженої редакційної корекції AC-10.5. 103 FR↔AC пари збігаються в обох напрямках. Матриці §6.2 незмінні: 49+25 клітинок, 9+5 allowed transitions рівні таблицям SRS. ER: 9 сутностей, 68 атрибутів зі storage types, 9 PK, 9 FK, 5 UK, 9 зв'язків; FR mapping 27/27, TX 10/10, 2 ADR. Candidate row має ті самі сім полів. Перевірено ациклічність графа компонентів, 9 fenced Mermaid blocks і баланс гілок sequence. Фактичний Mermaid parser/GitHub rendering НЕ перевірено. Це перевірка артефактів, не програмного застосунку.

#### Обмеження та наступний крок

Gate: READY FOR API CONTRACT DRAFT / CONDITIONAL FINALIZATION. Відкриті точні HTTP schemas/routes, malformed/validation precedence, unknown commit recovery, moderator probing, clock policy, parallel PATCH, tuning/runtime verification. UI/AI deferred за попереднім scope. Незалежне людське рев’ю PENDING; всі implementation/execution tests NOT RUN. SRS v1.2 не створено, G1–G4/Figma/GitHub не змінено. Не створено код застосунку, SQL migrations, api-contract.md, traceability.csv. Докази фактичного рев’ю, погодження викладача та Git history додати лише після їх отримання.

---

### LR1-INT-07 — REST API Contract

**Дата, модель/режим, учасник:** 28.11.2026, ChatGPT Plus (Auto), Тимбота Гліб.

#### Вхід і мета

SRS v1.1; методичка; G1–G4; requirements v0.4, architecture v0.1, LR1-INT-06; S12 (Вставлений текст(5).txt) з явними погодженнями. Мета — повний REST API Markdown, синхронізація requirements v0.5/architecture v0.2, без реалізації та Git. Користувач повідомив про ізольовану перевірку generated column SQLite 3.46.1 для чотирьох ID; це стороння перевірка, не результат тестування застосунку.

#### Прийняті рішення та критична оцінка

Погоджено per-field LWW, recovery 500 COMMIT_OUTCOME_UNKNOWN, known review cycle 409/unknown 404, clock fail closed, revocation restored sessions, read freshness. Відхилено universal version/ETag, idempotency table, review grants, push/WebSocket, full candidate model, generic status PATCH; причини — явний scope, privacy, мінімальна складність, збереження 68 полів. D-79–84 accepted; D-85–88 DESIGN, transport/schema/path conventions not teacher approval. Для модерації history ordinal не доводить перегляд саме цим модератором; залишковий probing/enum, same-field lost update, unknown commit і UI realtime ризики збережені. FastAPI automatic validation не гарантує пріоритет; перевірено офіційні сторінки Using Request Directly/Handling Errors, обрано staged explicit validation із окремою майбутньою Swagger metadata.

#### Результат та верифікація

Створено docs/api-contract.md, docs/requirements.md v0.5, docs/architecture.md v0.2. 26 операцій (24 core, health, AI), 43 reusable schema definitions, 55 structural JSON Schema validations, 27/27 FR incl CLI. Програмно зіставлено §2–4 та матриці v0.4, ID FR/US/AC/D/CH, ER block, Mermaid count і ADR headers. Аналіз RBAC, error and TX consistency — AI review, не execution tests. 79/79 base AC повторно звірено з DOCX SRS (нормалізація пробілів і попередня редакційна корекція AC-10.5); 66 HTTP blocks, 50 JSON bodies з Content-Length перевірено програмно. 79 base AC, 15 additional, 9 tables/68 fields, 14 allowed edges unchanged. 88 D, 33 CH. DEF-08/09/10 fixed in specification; runtime verification pending.

#### Обмеження та подальша робота

Немає запуску FastAPI, HTTP calls, OpenAPI YAML validation, pytest/benchmark, Git commits, незалежного human review; Mermaid rendering не перевірявся. Повні промпти збережені у чаті; до репозиторію додати фактичний evidence/commit тільки після виконання. Індивідуальний внесок не встановлено. Next: traceability.csv, human cross-review, report/Git/video.

---

## LR1-INT-08 — Фінальна простежуваність та аудит

**Дата, модель/режим, учасник:** 29.11.2026, ChatGPT Plus (Auto), Тавдгірідзе Давид. **Вхід:** точні локальні файли requirements v0.5, architecture v0.2, API v0.1, SRS v1.1, методичка, G1–G4, LR1-INT-03–07, `Вставлений текст(6).txt` із результатами іншого AI-сеансу. **Запит:** «Не починай проєктування заново», сформувати повноцінний traceability.csv і шість артефактів, виправити FR-20, FR-01/04 та applicability помилок, перевірити весь комплект.

**Результат:** requirements v0.6, architecture v0.3, API v0.2, 370 рядків CSV, цей журнал і lab-01.md. FR-20 розширено до читання Closed, Create/Submit guards, Resume/Save без Submit, дозволених Withdraw/Company transitions; FR-01/04 зв’язано з AC-10.2/LR1-AC-04; COMMIT_OUTCOME_UNKNOWN вилучено з 12 GET, API-12 і API-26, залишено тільки для фактичних write commits. Редакційні корекції F8-01–04 — requirements §16.1, без нових бізнес-рішень D/CH. **Прийнято:** збереження 88 D, 33 CH, 27 FR, 94 AC, 11 NFR; core знаменник 24; UI окремо. **Уточнено:** SR-05 strict realtime залишається PARTIAL; формальне ID coverage не гарантує семантичної завершеності. **Спосіб перевірки:** Python csv повторно прочитано, перевірено унікальні trace/test IDs, відсутність дубльованих записів, referenced IDs, 49+25 матричних сценаріїв, 24/24 core chains та 27/27 full design chains; 79 AC зіставлено з DOCX, матриці та 9 Mermaid блоків збережено; 43 JSON Schema defs, 66 HTTP blocks, 50 JSON bodies/Content-Length, 52 named structural validations; аналітична звірка error scope, RBAC, source/FR/AC/API. Докази — requirements §16. **Обмеження:** не створено/запущено FastAPI/pytest/SQL/OpenAPI, не виміряно performance, Mermaid renderer не запускали, UI та незалежне людське рев’ю PENDING; усе NOT RUN. GitHub не змінено. **Commit:** `lab01-spec`.

## Показові приклади критичного використання AI

| Випадок | Пропозиція/прогалина, рішення і обґрунтування | Перевірка та доказ |
|---|---|---|
| Застарілий цикл модерації | Перевірка лише Pending Review не захищає повторну модерацію. Користувач погодив review_revision, згодом known-cycle 409/unknown 404 без приватних даних. | DEF-01; D-61/81; requirements §6.9/6.11; MOD-03/04 NOT RUN. Контрприклад двох циклів перевірено аналітично. |
| Застаріла Application команда | Under Review→Rejected і Interview→Rejected обидва дозволені, тому одного поточного статусу недостатньо. expected_status — обов’язковий transient параметр. | DEF-02; D-62; STALE-01 і матриці, не runtime. |
| SQLite 409/500 | Відмовлено у прирівнюванні lock/unknown integrity до бізнес-конфлікту. 409 лише підтверджене правило, 500 internal; timeout/benchmark не вигадуються. | D-60/74; ERR-INTERNAL_ERROR, ERR-01; майбутній fault injection. |
| Reference без MAX+1 | Обрано generated column printf('APP-%06d',id) від INTEGER PK, без ручного лічильника; конкурентна унікальність. | D-55/68; architecture §5.3, документація SQLite. Користувач у запиті етапу 7 повідомив про ізольовану SQLite 3.46.1 перевірку ID 1, 999999, 1000000, max signed int64: усі 4 коректні. Це інший AI-сеанс, не перевірка середовища учасників, не тест застосунку. |
| UTC і порядок історії | Запропоноване монотонне штучне підняття wall-clock timestamp відхилено: UTC фактичний, committed ID для порядку переходів, clock anomaly fail closed. | DEF-08; D-65/70/82; CLK-01/02 NOT RUN. |
| Rollback та unknown commit | Обіцянка rollback при будь-якому збої суперечила невідомому outcome. 500 COMMIT_OUTCOME_UNKNOWN, recovery read, не blind retry; не для read-only endpoint. | DEF-09 D-80; API §8/12; REC-SG…MR і ERR-COMMIT_OUTCOME_UNKNOWN. |
| AI privacy | Лише виключення structured contact полів недостатньо, бо контакти можуть бути в тексті/списках. Allowlist і маскування розпізнаваних контактів, no raw logs; не гарантія виявлення всіх PII. | DEF-03; D-63; AI-P01/02, ЛР4 NOT RUN. |

Додаткові програмні звірки у координаційному AI-сеансі повідомляв користувач у вступних частинах наступних запитів (редакції v0.1–0.5). Не приписуємо їх цьому сеансу. Виконані тут перевірки — тільки текстові артефакти. Попередній індивідуальний аналіз до AI виконано та зафіксовано в lab-01.md (§5); посилання на AI-чат додано вище, записи перехресного рев’ю зафіксовано в lab-01.md (§5); фінальну версію зафіксовано тегом `lab01-spec`.

---

## LR2-INT-01 — Initial Analytical Audit & Team Decisions

**Дата:** 30.11.2026 (за контекстом ЛР2; точний час не встановлено). **Інструмент:** ChatGPT, аналітична взаємодія; Codex не використовувався. **Вхід:** SRS v1.1, шість завантажених артефактів ЛР1, методичні рекомендації ЛР2 з додатками А–Б, наявний GitHub-репозиторій. **Запит (резюме, не дослівна цитата):** провести аналітичний аудит готовності до ЛР2, визначити нормативний core, узгодити масштаб і зрізи, приймальні сценарії, контрольований AI-патч, варіанти експерименту та запитання команді; не створювати код, Skill, SQL, config, фінальний звіт чи Git-зміни до погодження.

**Фактично виконано у LR2-INT-01:** проаналізовано методичку (13 сторінок, у тому числі додатки); перевірено локальні ID та структуру артефактів, GitHub metadata і дерево. Встановлено 27 FR (24 core, 3 AI deferred), 10 US, 79 базових AC і 15 додаткових, 7 базових/4 навчальних NFR, 9 ER-сутностей/68 атрибутів, 26 REST operations (health + 24 core + AI), 14 дозволених переходів; 88 D і 33 CH. Виявлено пошкоджений локальний CSV: 370 фізичних рядків даних, але 330 логічних записів стандартного парсера. GitHub-файли за SHA не всі збігалися з локальними; змістова еквівалентність на цьому етапі ще не підтверджена. Репозиторій на перевіреному snapshot не містив app/tests/skills. Виокремлено teacher adaptation, runtime, людське рев’ю та проблеми evidence як відкриті.

**Запропоновано (не реалізовано):** шість макрогруп SIM-S01–SIM-S06, M01–M14, 20 тематичних сценаріїв LR2-T01–20; A01 як обмежений Draft→Submitted; три кандидатні пари для AI/no-AI експерименту; план артефактів та Git gates. Сформовано LR2-Q01–16; відповіді команди надані в наступному запиті LR2-INT-02, а не приписані цьому сеансу. Остаточну пару company_id/work_format та розташування A01 всередині M09/M07 experiment до інтеграції уточнено у LR2-INT-02. **Обмеження:** не виконано код/тести/SQLite runtime/Skill, не проведено людського рев’ю, не підтверджено погодження викладачем; full byte/content reconciliation залишалася наступним кроком. Точний текст промпту, модель/режим, виконавець, незалежний reviewer і час не встановлені. **Commit:** відсутній. **Підсумковий статус LR2-INT-01:** WAITING FOR TEAM DECISIONS.

---

## LR2-INT-02 — Baseline Reconciliation & Implementation Preparation

**Дата:** 30.11.2026. **Інструмент:** ChatGPT (аналітична робота; Codex не запускався). **Вхід:** рішення команди LR2-Q01–16, шість локальних артефактів ЛР1, SRS v1.1, методичка ЛР2, попередній аудит, фактичні GitHub-файли `main` / `lab01-spec`. Індивідуальний виконавець або рецензент не встановлений. **Запит:** звірити baseline, відновити CSV без втрати семантики, підготувати канонічну документацію, деталізувати зрізи, AI-draft, експеримент і Codex workflow без реалізації, Skill чи Git-змін.

**Фактично виконано:** GitHub connector підтвердив однаковий commit гілки й тегу `99b923126dee22e7f3d86cc503da8d196c60b059`; отримано шість текстів і blob SHA. Прямий git-доступ із sandbox не спрацював (DNS). Точні байти всіх шести віддалених файлів відтворено за отриманим вмістом/різницями та підтверджено їх Git blob SHA. Локальний CSV мав 370 фізичних рядків даних, але лише 330 логічних записів при стандартному розборі. Зворотне декодування повторної серіалізації відновило 370 записів × 23 колонки, унікальні TR/test ID та всі expected results. Збережено 8510/8510 полів відновленого локального файла; 8503/8510 тотожні GitHub, сім відмінностей — notes TR-0355–0361 про непідтверджене рев’ю. Strict CSV parsing, ID checks і перевірка SHA успішні. Створено повні канонічні файли docs/, звіт, план та audit evidence; історичний lb1/ і тег не змінено.

**Критичні рішення:** HUMAN REVIEW NOT VERIFIED, а не твердження про те, що рев’ю не проводилося. Нормативні FR/AC/API/D/CH не переписано. TC-LR2-01: історичний TR-0160 CLOSED-02 змішує read reason CLOSED з write error APPLY_CLOSED; застосовується явний API schema, CSV expected_result при механічному ремонті збережено. Запропоновано company_id/work_format для чистих точних предикатів після однакової upstream validation замість direction/work_format із різною нормалізацією. Жеребкування й експеримент ще не виконано. M09 A01 AI-draft після M08, до завершення M09; окреме людське рев’ю та Skill v1 після фактичного досвіду. Експеримент M07 до інтеграції предикатів.

**Перевірка плану:** 24/24 core FR, 25/25 API включно з health, 83 core AC (69 базових + 14 додаткових), 105 базових FR↔AC пар у §3 і §4.1 без розбіжностей. 20 тематичних сценаріїв посилаються на 170 наявних future_test_id; це покриття ідентифікаторів, а не виконання тестів. Документаційні докази: baseline-reconciliation.md, lr2-implementation-plan.md, ../audit/verification.json, ../audit/core-coverage-index.csv, ../audit/local-vs-lab01-spec.diff.

**Обмеження:** instructor approval OPEN; HUMAN REVIEW NOT VERIFIED; Codex/Skill discovery, SQLite runtime preflight, application tests, Ruff, benchmark, experiment, UI — NOT RUN. Код, Skill, SRS v1.2, commits і tags не створено; GitHub не змінено. Історичні записи ЛР1 залишено без переписування; їхні твердження про людське рев’ю не є підтвердженим поточним доказом. **Commit цієї взаємодії:** відсутній. **Статус:** BASELINE PREPARED — PENDING INSTRUCTOR APPROVAL AND SKILL V0 REVIEW.


---

## LR2-INT-03 — Skill v0 Development & Codex Preparation

**Дата:** 30.11.2026. **Інструмент:** ChatGPT (підготовка документації, локальна Python/PyYAML перевірка та читання офіційної документації OpenAI). Codex не запускався. **Вхід:** прийнятий baseline LR2-INT-02, canonical docs/, audit/verification.json, core-coverage-index.csv, LR2-Q01–16, методичка §2–4 і додатки А–Б (повторно прочитано), запит LR2-INT-03. **Мета (резюме):** створити локальний Skill v0, довідник усіх груп/підзрізів, рівно шість read-only selection probes, Codex setup, діагностичний промпт, фактичний журнал і машинну перевірку без backend/GitHub mutations.

**Виконано:** створено `.agents/skills/internship-slice/SKILL.md` (46 фізичних рядків, YAML name/description, 518 символів description), `references/slices.md` (6 макрогруп + 14 підзрізів, G2, A01, M07, TC-LR2-01); `docs/lr2-skill-selection.md` (3 positive + 3 negative, усі NOT RUN), `docs/lr2-codex-setup.md` (локальний CLI як рекомендований спосіб, окремі людські Git actions, read-only diagnostic prompt). Визначено exact allowlist/plan approval, safety inspection перед pytest/Ruff, максимум дві автоматичні repair attempts, STOP при невдачі/конфлікті/потребі поза scope, людське приймання. A01 — після M08 і перед рештою M09, первинний AI-draft до людських правок, окремий Skill v1 commit лише після реального досвіду. M07 — обидві гілки після жеребкування, агент лише для AI-гілки, no-AI не генеровано. TC-LR2-01 збережено як контрольоване уточнення, TR-0160 не редаговано. Відсутній історичний запис LR2-INT-01 вставлено перед LR2-INT-02 на підставі попереднього аудиту, без вигаданої дослівної цитати.

**Фактична структурна перевірка:** Python відтворив Git blob SHA шести вхідних канонічних файлів — 6/6 збіглися з verification.json; CSV strict 370 × 23, 370 унікальних TR/test IDs, усі NOT RUN. PyYAML успішно розібрав frontmatter, name відповідає каталогу, description один рядок з позитивними/негативними межами. За визначеннями вимог/API та CSV перевірено 24/24 core primary FR, 25/25 API включно з health, 83 core AC (69 + 14), 20/20 LR2-T, 155 прямих future_test_id у довіднику, 170 test ID з 20 тематичних рядків плану; невідомих ID 0, розбіжностей primary ownership із core-coverage-index 0. Перевірено 258 числових посилань у рядках M01–M14 на наявні заголовки секцій, а також наявність шестих джерельних шляхів у сукупному baseline+overlay. Перевірка 6 probes підтвердила 3/3, жодної явної назви Skill у тексті запитів та 6 рядків NOT RUN. Початковий автоматичний контроль формулювання одного негативного запиту вимагав імперативної заборони редагування; wording уточнено до будь-якого реального запуску і повторна перевірка пройшла. Це перевірки артефактів, не Codex selection, application testing чи незалежне рев’ю.

**Джерела актуальних можливостей Codex:** https://learn.chatgpt.com/docs/build-skills (repo-root `.agents/skills/`, implicit selection), https://learn.chatgpt.com/docs/agent-approvals-security, https://learn.chatgpt.com/docs/non-interactive-mode, https://learn.chatgpt.com/docs/developer-commands, https://learn.chatgpt.com/docs/codex/cli, https://developers.openai.com/blog/eval-skills. Перевірено 30.11.2026. Інструкції клієнта/CLI потребують фактичного підтвердження на ПК команди. Read-only probes перевірятимуть намір обмеженого патча, не фактичну реалізацію; відсутність trace не є доказом вибору або невибору. За потреби documented manual fallback, без підміни автоматичного selection.

**Вихідні артефакти:** 6 запитаних повних файлів + `docs/evidence/lr2-skill-verification.json` (детальні метрики та hashes), ZIP overlay із правильними шляхами. Нормативні документи ЛР1 не переписано; ai-log.md розширено без видалення попередніх записів. **Обмеження:** instructor approval OPEN; HUMAN REVIEW NOT VERIFIED; Codex install/discovery/selection NOT RUN; pytest/Ruff, SQLite runtime preflight, experiment NOT RUN; GitHub не змінено; app/tests, implementation commits та tags не створено. Кількість core modules перевищує орієнтир методички, це питання вже винесене на погодження. Точний виконавець/рецензент у команді, фактичний Codex version/model, коміти та час execution не встановлені. **Commit:** відсутній. **Статус:** SKILL V0 DRAFT PREPARED — PENDING CODEX SELECTION VERIFICATION AND INSTRUCTOR APPROVAL.


---

## LR2-INT-04 — Read-only діагностика

У `lab02-preparation` HEAD і `lab01-spec` вказували на `99b923126dee22e7f3d86cc503da8d196c60b059`. Наявні всі 17 підготовлених невідстежуваних файлів. Історичні каталоги `lb1/` та `pract 1-2/` збігалися з baseline. Виявлено 11 входжень Python 3.12 на 10 рядках у шести файлах, відсутній історичний diff і розбіжність хешу поточного журналу зі знімком LR2-INT-02. Причину розбіжності на цьому етапі не встановлено. За даними учасника локально перевірено Python 3.14.5 і SQLite 3.50.4. У PowerShell цього сеансу `py` і `python` були недоступні. `internship-slice` присутній у каталозі Available skills Codex. Implicit selection — NOT RUN. Підготовлено план правок без змін файлів чи Git. Статус — WAITING FOR CHANGE APPROVAL.

---

## LR2-INT-05 — Погоджена актуалізація документації та структурна верифікація

Після явного погодження внесено LR2-D-01 і оновлено технічні вимоги, інструкції G2 та версію в N03 до першого запуску. Ціль — Python 3.14. Python 3.14.5 і SQLite 3.50.4 перевірено на комп’ютері одного учасника з Windows, Visual Studio Code та OpenAI Codex. Для SQLite 3.50.4 застосовується DELETE, доки виправлення WAL-reset bug не підтверджено. Історичне LR2-Q09 збережено з позначкою про заміну. Політика явних транзакцій збережена.

Node.js підтвердив збереження 47 572 попередніх байтів журналу. Історичний SHA-256 LR2-INT-02 відтворено з двох незмінених блоків по обидва боки вставки LR2-INT-01, до додавання LR2-INT-03. Підтверджено SHA-256 SKILL.md, структуру його YAML frontmatter, шість макрогруп і M01–M14, покриття 24 core FR, 25 API включно з health, 83 core AC і 20 тематичних сценаріїв. Матриця має 370 записів × 23 колонки, унікальні TR і future_test_id, усі NOT RUN. П’ять selection-запитів байтово збережено, N03 очікує NO, усі шість probe — NOT RUN. Discovery підтверджено через Available skills у цьому сеансі Codex. Історичні каталоги, нормативні матеріали й попередні verification JSON збережено. Backend відсутній.

Сумісність залежностей — NOT VERIFIED. SQLite runtime preflight, pytest та Ruff — NOT RUN. Погодження викладачем масштабу та декомпозиції — OPEN. Commit і tag не створено. Доказ — `docs/evidence/lr2-int-05-verification.json`. Статус — DOCUMENTATION UPDATED — PENDING REVIEW AND COMMIT.

---

## LR2-INT-06 — Серія контрольних запитів Skill v0

За повідомленням студента виконано шість проб у шести окремих сеансах Codex. P01 явно повідомив про вибір Skill, у фінальній відповіді P02 такої заяви немає, P03 послався на `references/slices.md`. N01–N03 залишилися в межах пояснення HTTP, чернетки README та інструкції з перевірки версій. Behavioral compliance — 6/6 за наданими описами відповідей. Незалежно підтверджений implicit selection / non-selection — 0/6. Discovery зафіксовано в LR2-INT-04. За описами відповідей і сукупним Git-знімком ознак порушення read-only не виявлено. Повна історія tool execution і окремі знімки для кожного сеансу не надані. Докази — [звіт](LR2-INT-06.md) і [машинозчитувані результати](evidence/lr2-skill-selection-results.json).

---

## LR2-INT-07 — Фіксація результатів і фінальна підготовка

Локально звірено гілку `lab02-preparation`, HEAD `b752f2b`, Git-стан перед правками та обидва SHA-256 із даними студента і попередніми доказами. Хеш `SKILL.md` збігається з LR2-INT-03 і LR2-INT-05. Хеш `references/slices.md` відповідає редакції після синхронізації G2 у LR2-INT-05. Оновлено протокол і журнал, додано звіт та JSON. Підстав для зміни description або повторення всієї серії не встановлено.

Документований fallback для реалізації — явний виклик `internship-slice` або ручна передача інструкцій, потрібної секції довідника й нормативних джерел. Погодження масштабу викладачем — OPEN. Незалежне людське приймання — NOT VERIFIED. Freeze очікує приймання. G2 не розпочато.

**SKILL V0 BEHAVIORAL CHECKS COMPLETED — IMPLICIT SELECTION NOT VERIFIED — PENDING HUMAN ACCEPTANCE AND FREEZE.**

---

## LR2-INT-08 — Приймання Skill v0 і готовність G2

04.12.2026. Користувач особисто прийняв Skill `internship-slice` v0 та документований ручний fallback. Незалежне підтвердження автоматичного вибору Skill відсутнє.

За повідомленням користувача викладач погодив тему. Погодження масштабу та декомпозиції ЛР2 залишається OPEN. Отримана критична перевірка ПЗ1 не є формальним погодженням ЛР2. Користувач явно дозволив почати програмну реалізацію без очікування додаткового погодження викладачем. Це рішення користувача про виняток із G1 щодо очікування погодження. Залишковий ризик полягає в тому, що викладач може вимагати перегляду масштабу чи декомпозиції та переробки реалізації або матеріалів ЛР2. Вимога зафіксувати Skill v0 тегом до першого implementation commit діє.

Codex підтвердив гілку `lab02-preparation`, HEAD `35d0d471df23f79e7498a318a542e142b6d6bcfc`, чистий робочий стан до цієї правки, наявність Skill і тег `lab01-spec` на `99b923126dee22e7f3d86cc503da8d196c60b059`. Локальний тег `lab02-skill-v0` відсутній. У PowerShell цього сеансу `py`, `python` і `pip` не знайдено. Шлях і версія інтерпретатора та SQLite у цьому середовищі не підтверджені. Python 3.14.5 і SQLite 3.50.4 на ПК учасника зафіксовані раніше в LR2-D-01. Сумісність залежностей — NOT VERIFIED. SQLite runtime preflight, pytest та Ruff — NOT RUN.

Статус G2 — підготовка плану. Програмні файли, коміти й теги не створено. Наступний крок — студент фіксує документаційний коміт і тег `lab02-skill-v0`, виконує preflight та підтверджує базовий хеш і дозволені файли першого патча.

---

## LR2-INT-09 — G2.1: середовище й залежності

Codex підготував `.gitignore` і `pyproject.toml`. Студент створив `.venv` на Python 3.14.5, встановив проєкт і dev-залежності, виконав `pip check` і smoke check. За результатами студента перевірки Pydantic v2, Argon2id hash/verify, email-validator без DNS, ZoneInfo Europe/Kyiv і FastAPI TestClient пройшли. Ruff 0.17.6 доступний. SQLite за повідомленням студента — 3.50.4.

Студент зафіксував 31 залежність у `requirements-lock.txt`, встановив їх у чистому `.venv-lock-check` і повторив `pip check` та smoke check — PASS. LOCK REPRODUCTION — PASS. `git check-ignore` підтвердив ігнорування обох середовищ. Версії за звітом студента: FastAPI 0.165.1, Pydantic 2.14.4, Uvicorn 0.55.0, argon2-cffi 25.1.0, email-validator 2.4.0, tzdata 2026.6, pytest 9.2.0, httpx 0.29.0, Ruff 0.17.6, Starlette 1.10.0.

TestClient в обох середовищах видав `StarletteDeprecationWarning` щодо httpx. Smoke checks пройшли, версії залишено за рішенням користувача. Результати виконання належать студенту. Конфігурацію та lock зафіксовано в `e4718b893a5aef7a69231cb62800f1dd6b0f8795`.

---

## LR2-INT-10 — G2.2: перевірка готовності

Користувач дозволив G2.2 за умови підтвердженого SQLite runtime preflight. Codex звірив чистий початковий стан на `lab02-preparation`, HEAD `e4718b893a5aef7a69231cb62800f1dd6b0f8795`, три конфігураційні файли в HEAD і тег `lab02-skill-v0` на `6b268b063cbd86a7ab83987281e0e81a885ad34f`. Запуск `.venv\Scripts\python.exe` завершився кодом 1 через відмову в доступі до базового інтерпретатора. SQLite runtime preflight — NOT RUN у Codex, результат студента очікується. Запланований режим журналу — DELETE. Програмний патч і тести очікують підтвердження preflight.

Студент підтвердив успішне виконання SQLite runtime preflight у терміналі VS Code і погодив план G2.2. Codex не виконував preflight. Додано `app/data/db.py` і `tests/repository/test_db_init.py`. Патч містить дев’ять таблиць, налаштування кожного connection, атомарну повторювану ініціалізацію та п’ять тестів із тимчасовими SQLite БД через `tmp_path`.

Переглянуто весь патч, імпорти, SQL і тестові fixtures. Тестові записи синтетичні, доступу до робочої БД та мережі в патчі немає. Спроби запуску pytest і Ruff завершилися в Python launcher кодом 103 через відмову в доступі до базового інтерпретатора. Обидві перевірки — NOT RUN, спроб виправлення за результатами тестів не було. Статус G2.2 — патч готовий до локальної перевірки та людського приймання.

Студент виконав перевірки G2.2 у VS Code: `pytest -q tests/repository/test_db_init.py` — `5 passed in 0.20s`, `ruff check app tests --select E4,E7,E9,F,I` — `All checks passed!`, `git diff --check` — PASS. SQLite runtime preflight також раніше пройшов у студента. Коміт G2.2 — `8db15b7f25f2bdde3a597488217a0dabdd9ad2aa`.

---

## LR2-INT-11 — G2.3: SQLite Unit of Work

Користувач дозволив G2.3. Початковий стан на `lab02-preparation` чистий, HEAD — `8db15b7f25f2bdde3a597488217a0dabdd9ad2aa`, тег `lab02-skill-v0` — `6b268b063cbd86a7ab83987281e0e81a885ad34f`. Погодження масштабу викладачем залишається OPEN, рішення користувача зафіксовано в LR2-INT-08.

Додано `app/data/uow.py` і `tests/repository/test_uow.py`. UoW використовує чинний `connect()`, відкриває `BEGIN` для read і `BEGIN IMMEDIATE` для write, вимагає явний commit запису й відкочує активну транзакцію на виході. Первинна помилка передається виклику, автоматичного повтору запису немає. Переглянуто повний патч, імпорти, транзакційні механізми і тести. Тестові БД ізольовані через `tmp_path`, дані синтетичні, зовнішніх викликів у патчі немає.

Спроби запуску pytest і Ruff у Codex завершилися в Python launcher кодом 103 через відмову в доступі до базового інтерпретатора. Обидві перевірки — NOT RUN. Спроб виправлення за результатами тестів не було. Патч очікує локальної перевірки та людського приймання.

Студент самостійно перевірив G2.3 у терміналі VS Code: `pytest -q` — `13 passed in 0.39s` (п’ять тестів G2.2 і вісім G2.3), `ruff check app tests --select E4,E7,E9,F,I` — `All checks passed!`, `git diff --check` — PASS. Коміт G2.3 — `cd54054f44a34c2b2024b111ac13308669d9b559`.

---

## LR2-INT-12 — G2.4: FastAPI Foundation

Користувач дозволив G2.4. Початковий стан чистий, гілка `lab02-preparation`, HEAD `cd54054f44a34c2b2024b111ac13308669d9b559`, тег `lab02-skill-v0` на `6b268b063cbd86a7ab83987281e0e81a885ad34f`. Файли DB, UoW, попередніх тестів і lock наявні в HEAD. Погодження масштабу викладачем залишається OPEN.

Додано `app/config.py`, `app/clock.py`, `app/main.py` і `tests/api/test_health.py`. Конфігурація приймає явний шлях до SQLite або читає `SIM_DB_PATH`; lifespan ініціалізує й перевіряє БД, а health використовує read UoW. Додано дев’ять тестів API-01, startup, ізоляції, OpenAPI/Swagger та годинника. Переглянуто патч, імпорти, lifecycle, обробку помилок і fixtures. Тестові БД ізольовані через `tmp_path`, запуск і health не використовують зовнішній LLM. Попередження TestClient не фільтрувалися.

Pytest і Ruff у Codex — NOT RUN: Python launcher завершився кодом 103 через відмову в доступі до базового інтерпретатора. Спроб виправлення за результатами тестів не було. Локальний запуск Uvicorn очікує ручної демонстрації та приймання G2.

Студент перевірив G2: pytest — `22 passed, 1 warning in 1.23s`, Ruff — `All checks passed!`, `git diff --check` — PASS. Uvicorn повідомив `Application startup complete`, Swagger UI та OpenAPI повернули HTTP 200. Попередження `StarletteDeprecationWarning` щодо httpx зберігається. Ручний `GET /health` із `utm_source` повернув очікуваний 422. Фактичний ручний результат запиту без параметрів не надано. Коміт завершення G2 — `dae9abc77d62f2f55c60647ed957419a958b85e7`.

---

## LR2-INT-13 — G3 / M01: Student і Company Signup

Користувач дозволив M01. Початковий стан на `lab02-preparation` чистий, HEAD — `dae9abc77d62f2f55c60647ed957419a958b85e7`, тег `lab02-skill-v0` — `6b268b063cbd86a7ab83987281e0e81a885ad34f`. Каркас G2, попередні тести й lock наявні. Погодження масштабу викладачем залишається OPEN.

Додано публічний API-02 і транзакції TX-01/TX-02. Реалізація валідує Student і Company Representative, створює акаунт, профіль або компанію та сесію в одній write-транзакції. Argon2id виконується до транзакції з обмеженням двох одночасних хешувань у процесі. У БД зберігається SHA-256 digest токена. Токен повертається лише після підтвердженого commit. Перевірка регресії годинника діє в пам’яті екземпляра SignupService. Додано тести LR2-T02/T03, зокрема конкурентний CT-06, rollback залежних вставок і змодельований непідтверджений commit.

Safety review охопив SQL, UoW, валідацію, хешування, токени, HTTP-відповіді та тестові fixtures. Бази створюються через `tmp_path`, email перевіряється без DNS, зовнішніх викликів у патчі немає. Спроби запуску pytest і Ruff в Codex завершилися кодом 103 у Python launcher через відмову в доступі до базового інтерпретатора. Pytest і Ruff — NOT RUN, спроб виправлення за їх результатами не було. Ручна перевірка API-02 очікує виконання студентом.

Студент перевірив M01 у VS Code. Перший pytest — `51 passed, 1 warning in 6.12s`. Ruff виявив дефект сортування імпортів I001 в AI-згенерованому `app/api/auth.py`. Студент виконав `.\.venv\Scripts\python.exe -m ruff check app/api/auth.py --select I001 --fix`, результат `Found 1 error (1 fixed, 0 remaining).` Повторний pytest — `51 passed, 1 warning in 4.68s` (22 тести G2 і 29 M01), Ruff — `All checks passed!`, `git diff --check` — PASS. Попередження щодо httpx залишається. Результату ручної демонстрації signup і вимірювань Argon2id не надано. Коміт M01 — `e49c354abc76abd229ab63bc54985f687ea064ce`.

---

## LR2-INT-14 — G3 / M02: Login, Sessions, RBAC і Staff CLI

Користувач дозволив M02. Початковий стан чистий, гілка `lab02-preparation`, HEAD `e49c354abc76abd229ab63bc54985f687ea064ce`, тег `lab02-skill-v0` на `6b268b063cbd86a7ab83987281e0e81a885ad34f`. Каркас, код M01, попередні тести й lock були в HEAD. Погодження масштабу викладачем залишається OPEN.

Додано API-03, API-04, Bearer/RBAC, одноразовий bootstrap, автентифікований локальний staff CLI, пакетне очищення сесій і команду відкликання активних сесій після перевірки годинника. Перевірка Argon2id виконується до write TX. Logout повторно перевіряє сесію в write TX. Паролі CLI вводяться через getpass. У відповідях і повідомленнях помилок виключено відкриті паролі, хеші та digest. Межі тестів — LR2-T04/T05; тестовий маршрут RBAC визначено лише у тесті.

Переглянуто патч, параметризацію SQL, транзакції, обробку часу й помилок, CLI та fixtures. Тестові БД ізольовані через `tmp_path`. Конкурентні сценарії використовують синтетичні дані. Pytest і Ruff у Codex — NOT RUN: Python launcher завершився кодом 103 через відмову в доступі до базового інтерпретатора. Спроб виправлення за результатами тестів не було. Ручна демонстрація M02 очікує студента.

Студент перевірив M02 у VS Code. Перший pytest — `66 passed, 1 warning in 13.55s`. Ruff виявив I001 в AI-згенерованому `app/services/auth.py`. Студент виконав `.\.venv\Scripts\python.exe -m ruff check app/services/auth.py --select I001 --fix`, результат `Found 1 error (1 fixed, 0 remaining).` Повторний pytest — `66 passed, 1 warning in 12.80s` (51 попередній тест і 15 M02), Ruff — `All checks passed!`, `git diff --check` — PASS. I001 повторився після аналогічного дефекту M01, це фактичний матеріал для Skill v1. Skill v0 і залежності не змінено. Попередження TestClient щодо httpx залишається.

---

## LR2-INT-15 — G3 / M03: перевірка baseline

Користувач дозволив M03. На `lab02-preparation` HEAD досі вказує на коміт M01 `e49c354abc76abd229ab63bc54985f687ea064ce`. Код і тести M02 присутні у робочому дереві, окремого коміту M02 не виявлено. Тег `lab02-skill-v0` вказує на `6b268b063cbd86a7ab83987281e0e81a885ad34f`. M03 очікує зафіксованого baseline M02. Програмний патч і тести M03 не створено. Ручна демонстрація G3 ще не виконана.

Після фіксації M02 Codex перевірив чисте робоче дерево на `lab02-preparation`, HEAD `f0ff0ced6dac0690e3f8546270ebbb7eb6149c7e` і підтвердив той самий тег Skill. Реалізовано API-05/06 для власного Student Profile. PATCH повторно перевіряє сесію і роль під write lock, зливає лише явно передані поля, перевіряє результуючий профіль і не оновлює no-op. Додано тести LR2-T06, зокрема ownership, межі валідації, rollback і одночасні зміни різних полів.

Переглянуто патч, групування імпортів, схеми, SQL, транзакції та тестові fixtures. Тестові БД ізольовані через `tmp_path`, перевірка контактного email виконується без DNS. Pytest і Ruff — NOT RUN у Codex: обидві спроби завершилися кодом 103 у Python launcher через відмову в доступі до базового інтерпретатора. Спроб виправлення за результатами тестів не було. Патч очікує локальної перевірки й приймання G3.

---

## LR2-INT-17 — Master Prompt M04–M14 та підготовка M04

Зареєстровано Master Prompt для послідовної реалізації M04–M14 в одному чаті з погодженням точного плану й людським прийманням кожного підзрізу. Контрольні точки M07 AI/no-AI та M09/A01 збережено. Погодження масштабу та декомпозиції викладачем залишається OPEN, рішення користувача задокументовано в LR2-INT-08.

Baseline до запису чистий: `lab02-preparation`, HEAD M03 `a8fad072366ac2c846b421ff554b0440ef7218f7`, тег `lab02-skill-v0` на `6b268b063cbd86a7ab83987281e0e81a885ad34f`. За повідомленням студента в M03 Ruff виявив F401 через невикористаний імпорт `typing.Annotated` у `app/api/profile.py`, студент видалив імпорт. Попередні I001 у M01 та M02 і F401 у M03 зафіксовано як матеріал для Skill v1. Під час LR2-INT-16 після вузьких дозволів Codex виконав `.\.venv\Scripts\python.exe -m pytest -q` — `95 passed, 1 warning in 25.09s`, і `.\.venv\Scripts\python.exe -m ruff check app tests --select E4,E7,E9,F,I` — `All checks passed!`. Обидві команди завершилися кодом 0, `git diff --check` пройшов. Попередження TestClient щодо httpx залишається. Ручна демонстрація G3 не підтверджена.

Skill v0 застосовано вручну. Підготовлено план M04 за FR-16/18, API-14–17, TX-06/09 та LR2-T10 з межами ownership, history й per-field PATCH. Програмний патч очікує погодження користувача.

Користувач погодив план, критерії та allowlist M04. На базі `a8fad072366ac2c846b421ff554b0440ef7218f7` додано API-14–17 за requirements, architecture й API contract. Створено `app/api/internships.py`, `app/services/internships.py`, `app/data/internships.py`, `app/data/history.py`, `tests/api/test_internships.py`, router підключено в `app/main.py`. Тести LR2-T10 покривають частини TC-AC-07.1/2/10/13-API, DT-08, PT-07/12, LWW-03 та AT-01 для M04. Send, модерація та їхні конкурентні сценарії очікують M05.

Safety review: переглянуто нові файли, імпорти, startup, параметризований SQL, ownership/RBAC, commit і rollback, HTTP-проєкції та fixtures. Тестові бази ізольовані через `tmp_path`, дані синтетичні, зовнішніх викликів у патчі немає.

Перший `.\.venv\Scripts\python.exe -m pytest -q` — `123 passed, 1 warning in 45.52s`, exit 0. Перший `.\.venv\Scripts\python.exe -m ruff check app tests --select E4,E7,E9,F,I` — I001 у довгому імпорті `app/api/internships.py`, exit 1. Codex переніс імпорт у багаторядковий блок за підказкою Ruff і повторив safety review. Після однієї спроби виправлення pytest — `123 passed, 1 warning in 43.62s` (95 попередніх і 28 нових випадків), Ruff — `All checks passed!`, обидва exit 0. `git diff --check` — exit 0, перевірки нових невідстежуваних файлів без пробільних діагностик. Попередження TestClient щодо httpx лишається. Патч очікує людського приймання та коміту.

---

## LR2-INT-18 — M05: Send, moderation and Close

Користувач прийняв M04, створив коміт і погодив план M05. Codex підтвердив чистий baseline `lab02-preparation` на `2eb4282532309261b8549e4e3e75f043b63bc25a`, тег `lab02-skill-v0` на `6b268b063cbd86a7ab83987281e0e81a885ad34f`. Skill v0 застосовано вручну.

За requirements, architecture й API contract реалізовано API-18–21, I01–I05, TX-06/07. У `app/api/internships.py`, `app/services/internships.py`, `app/data/internships.py` і `app/data/history.py` додано company commands, чергу й рішення Moderator, перевірку циклів через історію та умовний перехід за статусом і ревізією. `tests/api/test_moderation.py` охоплює M05-частини LR2-T11–T13, TC-AC-07.3/8/12-API, MAT-INT-12/42/23/24/35/51, PT-14, DT-13, CT-04, MOD-03/04 і CLOSED-08. Окремо перевірено відсутність змін за STALE_REVIEW, конкуренцію двох модераторів і rollback стану, ревізії, snapshot, коментаря й історії при відмові вставки. Наскрізні Closed-guards каталогу й заявок потребують наступних підзрізів.

Safety review охопив повний патч, імпорти, підключення router, проєкції, параметризований SQL, write TX, RBAC/ownership і fixtures. Тестові БД ізольовані через `tmp_path`, дані синтетичні. Перший `.\.venv\Scripts\python.exe -m pytest -q` — `134 passed, 1 warning in 78.15s`, exit 0. Перший `.\.venv\Scripts\python.exe -m ruff check app tests --select E4,E7,E9,F,I` — I001 у розширеному імпорті Pydantic, exit 1. Одне механічне виправлення імпорту за підказкою Ruff і повторний safety review. Повторний pytest — `134 passed, 1 warning in 75.47s` (123 попередні та 11 нових випадків), Ruff — `All checks passed!`, обидва exit 0. Зберігається відоме попередження TestClient щодо httpx. `git diff --check` пройшов, новий файл без пробільних діагностик. Патч очікує людського приймання.

---

## LR2-INT-19 — M06: Published catalogue та деталі практики

Користувач прийняв M05, створив коміт і погодив M06. Початковий стан чистий: `lab02-preparation`, HEAD `aa83809d695ca2af1f1f3c30333730e87a9c61e3`, тег `lab02-skill-v0` на `6b268b063cbd86a7ab83987281e0e81a885ad34f`. Skill v0 застосовано вручну.

Реалізовано FR-06/08 і read-частину FR-09 за API-07/08. Змінено `app/api/internships.py`, `app/services/internships.py` і `app/data/internships.py`; додано `app/domain.py`, `app/data/applications.py` і `tests/api/test_catalogue.py`. Доменний guard і пошук блокувальної заявки доступні для повторного використання M08. LR2-T07/T09 перевірено в межах M06: Published/expired у каталозі, Closed за прямим URL, рольові проєкції, включний дедлайн Europe/Kyiv і пріоритет причин на збережених записах. За TC-LR2-01 API-08 повертає `CLOSED`, тоді як `APPLY_CLOSED` зарезервовано для write error. TR-0160/CLOSED-02 не змінено і не позначено PASS. Остаточна перевірка фільтрів API-07 належить до M07.

Safety review охопив повний diff, імпорти, SQL, read UoW, Bearer/RBAC, проєкції та fixtures. Записи synthetic, усі БД ізольовано через `tmp_path`. `.\.venv\Scripts\python.exe -m pytest -q` — `138 passed, 1 warning in 87.47s` (134 попередні та 4 нові випадки), exit 0. `.\.venv\Scripts\python.exe -m ruff check app tests --select E4,E7,E9,F,I` — `All checks passed!`, exit 0. `git diff --check` — exit 0, нові файли без пробільних діагностик. Дефектів за перевірками не виявлено, спроб виправлення 0. Попередження TestClient щодо httpx лишається. G4 очікує приймання і коміту M06. Виконання зупинено перед контрольною точкою M07 AI/no-AI.

---

## LR2-INT-20 — G5: спільний baseline експерименту M07

Користувач прийняв M06, погодив контракт, сигнатури, тестові критерії, allowlist і збір доказів для експерименту. Початковий стан чистий: `lab02-preparation`, HEAD `fc6434ee406e0fda446ffaeb5fff8b6df583ff83`, тег `lab02-skill-v0` на `6b268b063cbd86a7ab83987281e0e81a885ad34f`. Skill v0 застосовано вручну. Джерела — API-07/CatalogueQuery, FR-07, LR2-T08, §8 плану ЛР2 та довідник M07.

Погоджено одночасний старт за §8, фактичне жеребкування людиною, два ізольовані робочі дерева зі спільного SHA, однакові Python/lock і правила вимірювання. Обидві гілки зберігають перший і фінальний SHA, час, виводи pytest/Ruff з кодами завершення та фактичні правки. Обмін реалізаціями й інтеграція лише після фіксації та приймання обох результатів. Недоступні метрики позначаються N/A з причиною.

В `app/domain.py` додано незмінну типізовану `CataloguePredicateInput` і дві сигнатури з `NotImplementedError`. У `tests/unit/test_catalogue_predicates.py` по чотири нейтральні випадки на A/B. Відсутній work_format у записі лишено для інтеграційної перевірки. `docs/experiment-lr2.csv` містить лише заголовок, який звірено із §8. Переглянуто повний diff та імпорти. Виклики сигнатур є лише в нейтральних тестах. Інтеграцію каталогу, Skill v0, нормативні документи й TR-0160 не змінено.

Codex виконав `.\.venv\Scripts\python.exe -m pytest -q --ignore=tests/unit/test_catalogue_predicates.py` — `138 passed, 1 warning in 87.50s`, exit 0. Окремі запуски `pytest -q tests/unit/test_catalogue_predicates.py -k task_a --tb=short` і відповідний `task_b` дали по `4 failed, 4 deselected`, exit 1, у всіх випадках через запланований `NotImplementedError`. Це перевірки підготовчого baseline. Перші результати виконавців ще не отримано. `.\.venv\Scripts\python.exe -m ruff check app tests --select E4,E7,E9,F,I` — `All checks passed!`, exit 0. `git diff --check` пройшов, невідстежувані файли без пробільних діагностик. Жеребкування не проведено. Спільний експериментальний SHA очікує людського коміту.

---

## LR2-INT-21 — Підготовка виконання M07-A

За повідомленням користувача жеребкування проведено й підтверджено учасниками. Тавдгірідзе Давид — AI-assisted, завдання A (`company_id`); Варченко Микола — No-AI, завдання B (`work_format`); Запорожець Олександр — незалежний спостерігач. Погоджено одночасний старт. Фактичний час START та результати виконання ще не надано.

Codex перевірив локальну `lab02-preparation`: HEAD `fc6434ee406e0fda446ffaeb5fff8b6df583ff83` досі є комітом M06. Нейтральні тести й CSV є у робочому дереві як невідстежувані файли, а сигнатури — як зміна `app/domain.py`. Спільний експериментальний commit у цьому baseline ще не підтверджено. Worktree A відсутній. Підготовлено команди для людської фіксації спільного SHA, окремого worktree A, ізольованого Python і доказів першого та фінального запусків. Запис жеребкування призначено для основної гілки окремо від спільного експериментального SHA.

До `START M07-A` програмних змін немає. Після старту погоджено тільки `matches_company_id`. Першу змістовну реалізацію фіксує студент, а перші pytest і Ruff зберігаються до виправлень. Ліміт після фіксації — дві автоматичні спроби виправлення. Статус — очікується людське приймання підготовки, підтвердження спільного SHA та START.

---

## LR2-INT-24 — G5: результати експерименту та інтеграція M07

Користувач прийняв аудит LR2-INT-23 і погодив CSV, докази, інтеграцію та контрольоване уточнення TR-0160. Початковий стан чистий: `lab02-preparation`, HEAD `680cdfd2cb7a178758a6da582d09a0062c5fe576`. Skill v0 застосовано вручну.

A, Тавдгірідзе Давид: baseline `d2b8cbe77894d37e688d253091619a82ef4a64a0`, first `ad2afd0fc07e73286cd9bcb6892c30f71dae2554`, final `e69e543d05ca870897b1b69daeaa39d09fb8247d`. Студент виконав перший і фінальний запуски: по 4 passed, 4 deselected, Ruff PASS, усі exit 0. Остаточний коміт порожній, змістовних виправлень 0. Файли доказів A перенесено без змін у `docs/evidence/m07/task-a/`; всі 13 SHA-256 збіглися з джерелом.

B, Варченко Микола: перевірений baseline `680cdfd2cb7a178758a6da582d09a0062c5fe576`, перевірений HEAD `origin/exp-m07-b` — `b3ba123f9eb1ce989dafb5eef92012ca3e8e0b46`. Виконавець повідомив no-AI, перший pytest 4 passed, Ruff PASS, 736 секунд і 0 змістовних виправлень. Окремо в LR2-INT-23 Codex повторив перевірку експортованого коміту: 4 passed, 4 deselected in 0.04s, Ruff PASS, обидва exit 0. Первинні логи, дата й часовий пояс, окремий first SHA та фінальний повторний запуск виконавця не підтверджені.

Відхилення: різні baseline SHA з однаковими кодом, тестами, lock і Skill (різниця лише в цьому журналі); B завершився до старту A; Stopwatch A не ініціалізовано; фактична гілка B має іншу назву; первинні докази B частково повідомлені. Підтвердження спостерігача Запорожця Олександра — PENDING. Обидві перші функціональні перевірки пройшли без змістовних виправлень за наявними доказами й повідомленням B. Швидкість не порівнювали, бо точна тривалість A невідома. CSV звірено із заголовком §8: два записи, по 24 стовпці, невідомі метрики N/A.

Інтеграція FR-07 / API-07: `matches_company_id` перенесено з `e69e543d05ca870897b1b69daeaa39d09fb8247d`, `matches_work_format` — з `b3ba123f9eb1ce989dafb5eef92012ca3e8e0b46`. Тіла зіставлено з вихідними файлами. Додано валідацію query, пошук підрядка Unicode casefold у title/description/requirements, нормалізовані exact direction/technology та AND усіх умов. Тести LR2-T08 і DT-16 охоплюють рольовий доступ, видимість Published, порожній результат, скидання та nullable work_format. UI Reset і повідомлення Empty State не перевірялися API-тестами. Нейтральні тести збережено.

Контрольоване уточнення TC-LR2-01: у `docs/traceability.csv` TR-0160 / CLOSED-02 для GET API-08 змінено старе `Closed, can_apply=false, причина APPLY_CLOSED` на `Closed, can_apply=false, причина CLOSED`. Джерела — `docs/api-contract.md` §3.2 `InternshipDetails`, §4 API-08 та `docs/lr2-implementation-plan.md` §5.3, TC-LR2-01. API-09/13 зберігають write error `APPLY_CLOSED`. Змінено один expected_result; статус виконання не змінено. Структура матриці — 370 записів по 23 стовпці; trace_id та future_test_id унікальні. Поправку підготовлено до окремої Git-фіксації.

Safety review: звірено повний diff, імпорти, рольову перевірку до валідації, параметризований read UoW, незмінність тестів A/B і залежностей, fixtures через `tmp_path`, заголовки CSV та хеші доказів. Codex: `.\.venv\Scripts\python.exe -m pytest -q` — `149 passed, 1 warning in 55.66s`, exit 0; окремий `pytest -q tests/unit/test_catalogue_predicates.py` — `8 passed in 0.03s`, exit 0; `.\.venv\Scripts\python.exe -m ruff check app tests --select E4,E7,E9,F,I` — `All checks passed!`, exit 0; `git diff --check` — exit 0. Дефектів за перевірками не виявлено, спроб виправлення 0. Відоме попередження TestClient щодо httpx лишається. G5 очікує людського приймання та окремих комітів. M08 не розпочато.

---

## LR2-INT-25 — G6 / M08: створення заявок

Користувач прийняв M07 з обмеженнями експерименту, створив коміти й погодив M08. Початковий стан чистий: `lab02-preparation`, HEAD `c0b05cc2a90ed1d54c26a63c13a501c20b007bf1`, тег `lab02-skill-v0` на `6b268b063cbd86a7ab83987281e0e81a885ad34f`. Skill v0 застосовано вручну.

За FR-09–11, API-09 і TX-03 додано `app/api/applications.py`, `app/services/applications.py` і `tests/api/test_applications.py`. Змінено `app/data/applications.py`, `app/data/history.py` та підключення router в `app/main.py`. Повторна перевірка сесії та guard M06 працюють у write UoW. Заявка з generated reference і перша подія null→Draft або null→Submitted записуються разом. Дублювання контролюють guard і наявний partial unique index. API-13/A01 не реалізовано.

Safety review охопив імпорти й startup, RBAC, параметризований SQL, порядок guard, rollback і невідомий результат commit. Тести LR2-T09/T14/T15 використовують лише синтетичні fixtures через `tmp_path`. Перевірено сценарії TC-AC-04.2/04.3-API, TC-AC-05.1–05.4-API, DT-10/11, AT-01, CT-01/05 і CLOSED-03 у межах API-09. Тести покривають повторну перевірку сесії, одночасне створення, гонку Close/Create, повторне подання, збій вставки історії та відсутність автоматичного повтору після непідтвердженого commit. Експериментальні докази й нейтральні тести M07 без змін.

Codex: `.\.venv\Scripts\python.exe -m pytest -q` — `161 passed, 1 warning in 45.73s` (149 попередніх і 12 нових випадків), exit 0. `.\.venv\Scripts\python.exe -m ruff check app tests --select E4,E7,E9,F,I` — `All checks passed!`, exit 0. `git diff --check` пройшов, нові файли без пробільних діагностик. Спроб виправлення 0. Відоме попередження TestClient щодо httpx лишається. M08 очікує людського приймання та коміту. M09/A01 і Skill v1 не розпочато.

---

## LR2-INT-26 — Незалежне людське рев’ю A01

Рев’юер — Варченко Микола. Дата — 06.12.2026. Baseline `94b86ff0bd85e91a01371e418e21dcb61ee42661`, AI-draft `e015405cdbf821096383f6e520885ead21b569bf`, тег `lab02-ai-draft`. Первинний AI-прогін — 175 passed, 1 warning in 65.32s. Автоматичних виправлень після першого запуску — 0.

За повідомленням рев’юера, на Python 3.13.5 повний pytest завершився під час збору з 1 warning, 9 errors in 0.79s, exit 2. Цільовий pytest — 1 warning, 1 error in 1.56s, exit 2. Ruff і git diff --check пройшли. Робоче дерево чисте, підтверджено п’ять дозволених файлів. Матриця — 8 PASS, 7 PARTIAL. Рішення — CHANGES REQUESTED.

REV-A01-01. Метод InternshipService.list з M04 затінював вбудований list в анотації moderation_queue з M05. Обидві зміни передували A01. Python 3.13.5 поза цільовою гілкою Python 3.14. На момент LR2-INT-26 обчислення анотації на 3.14.5 мало статус PENDING. Результати збору тестів на 3.13.5 стосуються середовища рев’юера.

REV-A01-02. Залежність від приватних HTTP-хелперів роутера практик з’явилася в M08. A01 додав місця використання двох хелперів. Збереження оригіналу в docs/evidence/a01/human-review.md — PENDING, оригінальний файл недоступний. Повторне людське приймання — PENDING.

---

## LR2-INT-27 — Виправлення за людським рев’ю A01

Користувач погодив план і allowlist. Початковий HEAD — `e015405cdbf821096383f6e520885ead21b569bf`, дерево чисте. Skill v0 застосовано вручну. `lab02-ai-draft` і `lab02-skill-v0` збережено.

На цільовому Python 3.14.5 до змін typing.get_type_hints(InternshipService.moderation_queue) завершився з TypeError: 'function' object is not subscriptable, exit 1. Збій виник при обчисленні анотації. Після перейменування на list_company_internships і оновлення єдиного API-виклику всі три перевірені методи повертають анотацію list[dict[str, object]]. REV-A01-02 виправлено перенесенням чотирьох спільних HTTP-хелперів до app/api/http.py. Порядок їх викликів і тіла обробників збережено.

OpenAPI отримано з чистого AI-draft до змін. Відсортований JSON після змін збігся з ним побайтово, SHA-256 `9d3186c7d00a968cd82d834f0acb02f377c050cf8b436e92970e77e7b8bb94a8`. Регресії перевіряють три анотації, імпорти й створення застосунку, OpenAPI, валідацію ID, HTTP-коди, envelope та пріоритети 404/409/422. Safety review охопив повний дозволений diff, нові файли, напрям імпортів і тестову ізоляцію через tmp_path.

Стандартний запуск допоміжних Python-команд повертав Access is denied. Версію Python, обчислення анотацій і порівняння OpenAPI виконано з вузьким дозволом. Першу команду побайтового порівняння перервано через NameError від передачі лапок, exit 1. Повторна команда завершилась з exit 0. pytest і Ruff виконано штатними командами.

Перший повний pytest — 184 passed, 1 warning in 63.44s, exit 0. Перший цільовий pytest — 23 passed, 1 warning in 10.23s, exit 0. Перший Ruff — I001 в імпорті нового тесту, exit 1. Один цикл виправлення: розділено імпорт fixture і константи та виправлено закінчення останнього рядка доданого запису журналу після діагностики git diff --check.

Фінальний повний pytest — 184 passed, 1 warning in 67.14s, exit 0. Фінальний цільовий pytest — 23 passed, 1 warning in 11.92s, exit 0. Фінальний Ruff — All checks passed!, exit 0. Collection errors у pytest цього етапу не було. Попередження щодо httpx у Starlette TestClient зберігається. git diff --check — PASS, окремі перевірки обох нових файлів без пробільних діагностик. Оригінал людського звіту і повторне незалежне приймання — PENDING.

---

## LR2-INT-27 — Доповнення до незалежного рев’ю A01

Рев’юер — Варченко Микола, 06.12.2026. За повідомленням користувача, незалежний повторний прогін виконано на незміненому `lab02-ai-draft` (`e015405cdbf821096383f6e520885ead21b569bf`) у чистому `.venv314` на Python 3.14.10 із залежностями з `requirements-lock.txt`. Ця версія входить у нормативний діапазон `>=3.14,<3.15`. Основне середовище розробки залишається на 3.14.5.

За звітом рев’юера, цільовий pytest — 14 passed, 1 warning in 4.57s; повний pytest — 175 passed, 1 warning in 39.54s; Ruff — All checks passed! Усі exit 0. Матриця — 14 PASS, 1 PARTIAL (R14). Помилка збору з Python 3.13.5 не відтворилася у звичайному pytest на 3.14.10. Рев’юер знизив критичність REV-A01-01 з Critical до Minor / Compatibility. REV-A01-02 — Minor. Окремий виклик get_type_hints на 3.14.5 до виправлення дав TypeError, як зафіксовано вище. Обидва погоджені виправлення залишаються в патчі.

Рішення щодо AI-draft — CHANGES REQUESTED. Повторне незалежне приймання саме remediation patch — PENDING. Повний REC-SU залишається частково покритим до API-11 у M10. Оригінали human-review.md та human-review-addendum.md у погоджених шляхах і доступних вкладеннях відсутні. Збереження й SHA-256 обох документів — PENDING.

Після внесення доповнення Codex повторив перевірки чинного remediation patch у .venv на Python 3.14.5. Повний pytest — 184 passed, 1 warning in 62.45s, exit 0. Цільовий pytest — 23 passed, 1 warning in 10.16s, exit 0. Ruff — All checks passed!, exit 0. OpenAPI-регресія та примусове обчислення трьох анотацій пройшли у складі обох прогонів. git diff --check — PASS. Нових програмних змін або циклів виправлення не було.

---

## LR2-INT-28 — Остаточне незалежне приймання A01 і Skill v1

AI-draft `e015405cdbf821096383f6e520885ead21b569bf` збережено в `lab02-ai-draft`. Первинний незалежний огляд на 3.13.5 — CHANGES REQUESTED. Повторний незалежний прогін AI-draft на 3.14.10 пройшов, після чого обидва зауваження збережено як мінорні. REV-A01-01 виник до A01 у коді M04/M05, REV-A01-02 — у M08. Патч виправлень `539650b4e9e605f2ec9bd8f8fd4643b2c7b51c48` є прямим нащадком AI-draft і предком вихідного HEAD `d49244e9581d8861171c7f959302e70327149c5f`.

Фінальне незалежне рішення Варченка Миколи від 06.12.2026 — ACCEPTED. У чистому .venv314 на Python 3.14.10 із requirements-lock.txt повний pytest — 184 passed, 1 warning in 41.62s, цільовий — 23 passed, 1 warning in 5.95s, Ruff — All checks passed!, git diff --check — PASS, усі exit 0. REV-A01-01 і REV-A01-02 — RESOLVED, R14 — PASS, нових зауважень немає. Повний REC-SU частково покрито до API-11 у M10.

Оригінали у docs/evidence/a01 звірено за SHA-256. human-review.md — c052e4d1e587a5463407378140ba7a699f8de10faf82deb227fe9285d35b094c; human-review-addendum.md — b1db851f578d02bea25f5da15be74e4c603db78682276e9070b291f20fb129dd; human-review-final.md — 22977a84946771bf43e4a28a35aea4601f06aa65c90292c3ed3d7c63079a6289. Перші два вже відстежуються. Фінальний скопійовано побайтово з наданої папки. Невідстежувану папку джерела залишено на місці.

Skill v1 додає перевірку затінення й get_type_hints за REV-A01-01, межі HTTP-хелперів за REV-A01-02, перевірку інтерпретатора й точний облік збору за незалежним рев’ю, перевірку імпортів за I001/F401, окремий огляд нових файлів, статуси покриття за REC-SU та вузький дозвіл або ручний fallback за LR2-INT-16. Frontmatter і description збережено, 48 фізичних рядків, description 518 символів, довідник і M01–M14 збережено. lab02-skill-v0, lock, нормативні документи й докази M07 без змін. Автоматична активація v1 — NOT VERIFIED. Людське приймання і Git-фіксація v1 — PENDING.

Регресія Codex на Python 3.14.5 — 184 passed, 1 warning in 60.73s, exit 0. Ruff — All checks passed!, exit 0. git diff --check — PASS, усі чотири невідстежувані файли перевірено окремо без пробільних діагностик. Програмних виправлень не було.

---

## LR2-INT-29 — Перевірка закриття G7 і меж решти M09

Користувач прийняв Skill v1. На lab02-preparation HEAD і lab02-skill-v1 вказують на 4fd42d5054321bf78ad4a139c9b3d6457a3c3706. Skill у робочому дереві збігається з тегом. lab02-skill-v0 вказує на 6b268b063cbd86a7ab83987281e0e81a885ad34f, lab02-ai-draft — на e015405cdbf821096383f6e520885ead21b569bf. Remediation 539650b4e9e605f2ec9bd8f8fd4643b2c7b51c48 є предком HEAD. Доказ незалежного ACCEPTED і коміти G7 підтверджено. Python чинного .venv — 3.14.5. Відстежувані файли на початку чисті, вихідна папка доказів A01-human-review-evidence лишається невідстежуваною. Умови закриття G7 виконано.

До реалізації Resume виявлено конфлікт між нормативним розширенням OpenAPI і тестом tests/api/test_a01_review_regressions.py, що порівнює SHA-256 усього OpenAPI з AI-draft. Перевірка в пам’яті підтвердила незмінений baseline-хеш і зміну хешу при додаванні документованого GET API-11. Застосунок не запускався, БД не створено. Тест поза погодженим allowlist і потребує окремого дозволу на адаптацію перевірки до розширюваного контракту. Продуктові файли й тести не змінено. Реалізація решти M09 та її pytest/Ruff — NOT RUN.

---

## LR2-INT-30 — Решта M09 та адаптація перевірки OpenAPI

Користувач погодив розширення allowlist лише файлом tests/api/test_a01_review_regressions.py. Baseline 4fd42d5054321bf78ad4a139c9b3d6457a3c3706, Skill v1 застосовано вручну, Python 3.14.5. Первинна перевірка SHA-256 усього OpenAPI встановлювала побайтову ідентичність AI-draft під час remediation. Цей тест зберігається в 539650b4e9e605f2ec9bd8f8fd4643b2c7b51c48. Для M09 та сама контрольна сума перевіряє весь попередній OpenAPI після виділення точно визначених доповнень. Дозволено GET API-11 для view=resume, POST API-12 без тіла і дві нові схеми StudentApplicationDetails та HistoryEvent. Нові операції та їхні схеми перевіряються регресіями Resume і Save. API-13 уже містив усі статуси та потрібні HTTP-коди, тому його OpenAPI, включно зі спільною схемою команд, перевіряється без винятків. Усі попередні сценарії A01 збережено.

Resume повертає власну Draft з історією в порядку changed_at,id і розрахованою можливістю Submit у read snapshot. Closed та прострочення не блокують читання. Save перевіряє власну Draft у read snapshot і не створює рядків, не змінює timestamps або історію. Withdraw A02–A04 повторно перевіряє сесію, ownership і expected_status у write TX. Умовний UPDATE та історія атомарні. Closed і expiry не блокують Withdraw. ID, reference і submitted_at збережено. Тести перевіряють stale, terminal, недозволені запити, один результат при двох Withdraw і rollback при відмові історії. Повний API-11 і REC-SU відкладено до M10, Withdraw/Accept — до M12.

Цільові перевірки. Resume — 14 passed, 1 warning in 4.94s, exit 0. Save разом із Resume та OpenAPI — 19 passed, 1 warning in 8.64s, exit 0. Withdraw та попередні A01-тести — 34 passed, 1 warning in 13.93s, exit 0. Спільний фінальний цільовий прогін — 32 passed, 1 warning in 18.57s, exit 0. Collection errors не було. У Resume та Save знайдено по одному I001 і виправлено порядок імпортів, по одній автоматичній спробі; у Withdraw — 0. Ruff після виправлень пройшов. Safety review охопив повний дозволений diff, нові невідстежувані файли, імпорти, синтетичні fixtures у tmp_path, ownership, пріоритети помилок, параметризацію SQL, атомарність і відсутність змін при конфліктах.

Фінальна повна регресія на Python 3.14.5 — 207 passed, 1 warning in 74.80s, exit 0. Ruff E4,E7,E9,F,I — All checks passed!, exit 0. git diff --check — PASS, усі сім untracked файлів без пробільних діагностик. Залишається попередження Starlette TestClient щодо httpx. Контрольні теги, Skill v0/v1, lock-файл, нормативні документи й докази без змін. M09 очікує людського приймання та окремого коміту.

---

## LR2-INT-31 — M10: власні заявки, історія та відновлення Submit

Початковий HEAD після M09 — 08b10760a559382ff702548ab9e6f0856049c4e0. Відстежувані файли були чисті, вихідна папка доказів A01 лишалася невідстежуваною. Skill v1 застосовано вручну, робоча версія збігається з тегом. Фактичний Python — 3.14.5. Контрольні теги, нормативні документи, lock-файл і докази не змінено.

API-10 повертає нормативну проєкцію власних заявок усіх статусів за id ASC. Єдиний фільтр internship_id, для невідомого або доступного лише як чужий запис — 200 []. API-11 повертає details за замовчуванням і зберігає resume тільки для Draft. Статус, історія за changed_at,id і можливість Submit обчислюються в одному read snapshot. Перевірено пріоритет ownership перед валідацією query, ізоляцію ролей, відсутність мутацій і консистентність під час паралельної підготовки Submit. Вибірка власних заявок приймає connection поточного snapshot і придатна для майбутнього Dashboard. Маршрут API-24 і unread-поля залишаються до відповідних етапів.

REC-SU / TR-0313 перевірено трьома незалежними сценаріями: підтверджений збій до commit із 500 INTERNAL_ERROR і незмінною Draft, фактичний commit із 500 COMMIT_OUTCOME_UNKNOWN, успішний commit із втратою відповіді до першого байта. У кожному випадку виконується авторизований GET API-11 за тим самим reference. У двох випадках зі збереженим записом перевірено Submitted, той самий ID і reference, submitted_at, одну подію Draft → Submitted та відсутність повторних commit або дублювання.

У test_application_resume.py змінено лише OpenAPI-очікування для view. У test_a01_review_regressions.py збережено SHA-256 AI-draft і додано звірку з фактичним OpenAPI прийнятого M09: 9f92a0e89528ab9733504015d667d7351d8b9f57a06663464ab30c2f3274d5cf. Новий GET списку перевіряється окремо, а для відтворення базового знімка змінюється лише документований параметр view. Схеми M09 і попередні операції перевіряються проти обох історичних контрольних сум у відповідних проєкціях.

Safety review охопив повний diff, імпорти й анотації, спільний positive_id, параметризацію SQL, ownership, snapshot, синтетичні fixtures та нові невідстежувані файли. Перший цільовий прогін — 28 passed, 1 warning in 10.84s, exit 0. Після додавання тесту snapshot цільовий прогін — 29 passed, 1 warning in 14.80s, exit 0. Ruff — PASS, exit 0. Автоматичних спроб виправлення за результатами перевірок не було.

Фінальна регресія на Python 3.14.5 — 222 passed, 1 warning in 79.10s, exit 0. Помилок збору не було. Ruff — All checks passed!, exit 0. git diff --check — PASS, нові файли перевірено окремо. Залишається попередження Starlette TestClient щодо httpx. REC-SU PASS у трьох перевірених сценаріях. M10 очікує людського приймання та Git-фіксації.

---

## LR2-INT-32 — G9 / M11: Company Candidate Projection

Baseline після M10 — d592a124a54b6b8e79c0339b53edcca801e09858. Відстежувані файли були чисті, вихідна папка доказів A01 лишалася невідстежуваною. Skill v1 застосовано вручну. Фактичний Python — 3.14.5. Підтверджено попередню повну перевірку REC-SU. Контрольні теги, нормативні документи, lock-файл і докази не змінено.

API-22 читає лише кандидатів із власної практики компанії. Перевірка сесії та ownership і вибірка виконуються в одному read snapshot. SQL вибирає сім дозволених полів із Application і поточного Student Profile, без даних User Account. Сервіс формує явну проєкцію. Draft виключено, Withdrawn повертається окремо, обидві групи впорядковано за внутрішнім id ASC. Перевірено порожні групи, nullable контакти, актуальність після редагування профілю, паралельне читання й відсутність мутацій. Перевірено 401, 403, 404 та 422, включно з пріоритетом scoped 404 над зайвими параметрами тіла чи query. LR2-T19, PRIV-01 і PRIV-02 покрито в межах API-22; перевірки команд API-23 залишаються в M12.

OpenAPI тест зберігає історичні хеші AI-draft і M09. SHA-256 фактичного OpenAPI прийнятого M10 — 48cd3f4664761d83204016a02d29a3e396b0f3e9b128355e7958c7e3e3f34be7. Явні доповнення — GET API-22, CandidateRepresentation та CandidatesResponse. Нові операція та схеми мають окремий тест контракту. Всі попередні операції й схеми перевіряються проти baseline; поведінка API-13 пройшла цільову регресію.

Safety review охопив точний allowlist, параметризований SQL, проєкцію персональних даних, RBAC, snapshot, обробку HTTP-помилок, імпорти й анотації, синтетичні fixtures та новий невідстежуваний тест. Цільовий pytest — 30 passed, 1 warning in 16.98s, exit 0. Ruff — All checks passed!, exit 0. Автоматичних спроб виправлення за результатами перевірок не було.

Фінальна регресія на Python 3.14.5 — 231 passed, 1 warning in 89.90s, exit 0. Помилок збору не було. Попередження стосується httpx у Starlette TestClient. git diff --check — PASS, нові невідстежувані файли перевірено окремо. M11 очікує людського приймання та Git-фіксації.

---

## LR2-INT-33 — G9 / M12: Candidate Status Transitions

Baseline після M11 — 728f6bf686913be3ec2b363e597d93fbcbd08727. Відстежувані файли були чисті, вихідна папка доказів A01 лишалася невідстежуваною. Skill v1 застосовано вручну. Фактичний Python — 3.14.5. Контрольні теги, нормативні документи, lock-файл і докази не змінено.

API-23 реалізує A05 Submitted → Under Review, A06 Under Review → Interview, A07 Under Review → Rejected, A08 Interview → Accepted та A09 Interview → Rejected. Перевірено пріоритет auth/role/path/scoped lookup перед валідацією бізнес-вводу, актуальні сесію, ownership, зв’язок заявки з практикою і expected_status у write UoW. Draft, чужа чи невідповідна заявка дають 404. STALE_STATE та STATE_CONFLICT не змінюють стан, timestamps, історію або сповіщення. Усі п’ять переходів перевірено після спливу дедлайну для Published і Closed. Два Accepted при places=1 підтверджують інформаційний характер поля. Відповідь API-23 повторно використовує сім дозволених полів API-22. PRIV-01 і PRIV-02 перевірено в частині API-23.

A08 змінює статус, додає подію історії та створює Accepted Notification з application_id, created_at і read_at=NULL у тій самій транзакції. Власник сповіщення визначається через Application.student_id. Збої вставки історії та сповіщення перевірено окремими SQLite-тригерами з повним rollback. Фактичний commit із непідтвердженим результатом викликає COMMIT_OUTCOME_UNKNOWN, одна спроба commit, один Accepted, одна нова подія й одне сповіщення. CT-03 перевірено для Accept першим, Withdraw першим та одночасного старту двох HTTP-запитів з Interview. В усіх випадках один 200, один 409 STALE_STATE, одна нова подія та notification лише при перемозі Accept.

OpenAPI M11, знятий до правок, має SHA-256 16cc2bd37f38bee528d0298e84d468408d4123903e8db48b822cd6983333e1d8. Регресія дозволяє лише новий POST API-23, окремо перевірений за шляхом, авторизацією, схемою запиту та семипольовою відповіддю. Попередні відбитки та перевірки AI-draft/A01, M09 і M10 збережено. Safety review охопив параметризацію SQL, ownership, атомарність, спільну проєкцію, імпорти й анотації, синтетичні fixtures та нові невідстежувані файли.

Цільовий прогін, включно з гонкою, A01–A04 та OpenAPI, — 57 passed, 1 warning in 67.85s, exit 0. Ruff — All checks passed!, exit 0. Автоматичних спроб виправлення за результатами перевірок не було.

Фінальна регресія на Python 3.14.5 — 255 passed, 1 warning in 248.10s, exit 0. Помилок збору не було. Попередження стосується httpx у Starlette TestClient. git diff --check — PASS, невідстежувані файли перевірено окремо. M12 очікує людського приймання та Git-фіксації.

---

## LR2-INT-34 — G9 / M13: Notifications and Dashboard

Baseline після M12 — ff30bcfd1124cf2809ad912d4ca2f067035f87ae. Відстежувані файли були чисті, вихідна папка доказів A01 лишалася невідстежуваною. Skill v1 застосовано вручну. Фактичний Python — 3.14.5. Контрольні теги, нормативні документи, lock-файл і докази не змінено.

API-24 використовує вибірку власних заявок M10. Авторизація, заявки, unread_count та latest_unread читаються в одному SQLite snapshot. Перевірено порожній і непорожній Dashboard, ізоляцію чужих даних, id ASC для заявок, created_at та id DESC для unread, відсутність мутацій і консистентність під час паралельного запису. API-25 перевіряє сесію, роль та ownership через Application у write TX і встановлює read_at один раз, умовним UPDATE. Повтор повертає те саме значення. Перевірено коди 401/403/404/422, відсутність змін статусу та історії і незмінність A08/TX-08.

NT-03–07 перевірено від A08 до Dashboard, явного Mark Read, повтору, повторного входу й відкриття того самого файла БД. REC-MR / TR-0318 охоплено трьома незалежними випадками: підтверджений збій до commit, фактичний commit із непідтвердженим результатом і втрата відповіді після успішного commit. В усіх сценаріях клієнт читає Dashboard перед явним повтором. Перевірено rollback першого сценарію, збереження read_at у двох інших, відсутність автоматичного replay, дублювання та змін історії.

OpenAPI M12 до правок — SHA-256 7b6532add433c380345b34258d2646a8c780b45bf0ce53b58c663b1b38534b51. Дозволені доповнення — GET API-24, POST API-25, DashboardRepresentation, NotificationRepresentation і NotificationReadResult. Нові контракти перевірено окремо, попередні OpenAPI відбитки та перевірки збережено. Safety review охопив параметризацію SQL, ownership, snapshot, транзакційну ідемпотентність, імпорти й анотації, синтетичні fixtures та нові невідстежувані файли.

Цільовий прогін M13 разом з A08, CT-03 та OpenAPI — 42 passed, 1 warning in 43.34s, exit 0. Ruff — All checks passed!, exit 0. Автоматичних спроб виправлення за результатами перевірок не було. Фінальний аудит усіх вимог і трасування залишається в M14.

Фінальна регресія на Python 3.14.5 — 264 passed, 1 warning in 221.74s, exit 0. Помилок збору не було. Попередження стосується httpx у Starlette TestClient. git diff --check — PASS, невідстежувані файли перевірено окремо. REC-MR — PASS для всіх трьох випадків TR-0318. M13 очікує людського приймання та Git-фіксації.

---

## LR2-INT-35 — G10 / M14: інтеграція та верифікація

Baseline після M13 — 4220331a2c6a33a0dfc5e7cc63199599d391d4ec. Відстежувані файли були чисті. Skill v1 застосовано вручну. Python 3.14.5, SQLite 3.50.4, pytest 9.2.0, Ruff 0.17.6. Теги, Skill, lock-файл, нормативні документи й докази M07/A01 без змін. У чистому тимчасовому середовищі встановлено всі 31 версію з lock і виконано pip check, exit 0. Це чистий повтор Codex, незалежне приймання ще очікується.

Реалізовано локальні CLI backup і restore-test, консистентне копіювання SQLite через Backup API, перевірки integrity/FK і публікацію без перезапису. Restore-test вимагає підтвердження maintenance, працює з окремим файлом і анулює відновлені сесії до публікації. Чинний CLI retention перевірено на межі семи діб, повторі й небезпечному годиннику. Робочі БД не використовувались у тестах. Ротація восьми запусків, права реального хоста та scheduler залишаються поза фактичним доказом цього етапу.

Початковий прогін обслуговування — 7 passed, 1 warning in 9.60s, exit 0. Початковий наскрізний — 41 passed, 1 failed, 1 warning in 76.27s, exit 1. Виправлення 1 у новому RBAC-тесті — порожній об’єкт є нормативним Create Draft, тому для негативного прикладу використано зайвий ключ. Окремий повтор виявив другу помилку fixture, 1 failed, 1 warning in 5.99s, exit 1. Виправлення 2 — передано валідну команду модерації для перевірки scoped 404 за §5.3. Фінальний об’єднаний цільовий прогін — 46 passed, 1 warning in 81.44s, exit 0. Продуктових виправлень після запусків не було. Ruff пройшов у звичайному й чистому середовищах. Мережу використовували лише через погоджене створення чистого середовища з lock.

Матриця LR2-T01–20 і результати конкретних test node ID — у docs/evidence/m14/final-verification.md. traceability.csv має 370 рядків і 23 стовпці; усі наявні execution_status залишено NOT RUN. Розбіжність між історичною колонкою та новими доказами потребує окремого погодженого оновлення. M07: послідовний старт, час AI-assisted N/A, частина первинних No-AI доказів відсутня, спостерігач PENDING. Автоматична активація Skill — NOT VERIFIED, масштаб у викладача — OPEN.

Фінальний pytest --durations=10: звичайне середовище — 309 passed, 1 warning in 333.41s, exit 0; чисте — 309 passed, 1 warning in 294.82s, exit 0. Collection errors не було. Попередження — Starlette TestClient щодо httpx. Десять найповільніших фаз обох запусків збережено в доказах. git diff --check та окремі перевірки нових файлів — PASS. Незалежний фінальний прогін, ручна демонстрація, актуалізація traceability і фінальний тег очікують окремого приймання.

---

## LR2-INT-36 — Фінальна документація та підготовка приймання

Підтверджено прийнятий програмний HEAD 5800942839c6bfb9f9a8ea148dbc61d64d4bed23. Skill збігається з тегом v1. Захищені артефакти, програмні файли, тести, lock і матеріали ЛР1 не змінено. Створено README, підсумковий звіт ЛР2, сценарій демо, шаблон незалежного приймання та матрицю фактичного внеску. Відсутній оригінал методички не реконструйовано.

pytest collection — 309 випадків, exit 0. Трасування звірено із зафіксованими прогоном M14 і тестовим кодом. Оновлено execution_status і notes для 63 записів, 53 PASS і 10 PARTIAL. У 307 рядків залишено NOT RUN. Структура 370 × 23, нормативні значення та уточнення TR-0160 збережені. README smoke через Uvicorn factory і ASGI TestClient на окремій БД — 200 health, Swagger і OpenAPI. Демо — NOT RUN; незалежне G10 — NOT VERIFIED; підтвердження спостерігача M07 — PENDING; погодження викладачем — OPEN. Фінальний тег очікує фактичного приймання.

## LR2-INT-38 · актуалізація доказів та підготовка командної інтеграції

Документаційний baseline a2083c7ad5644426391f42a4ad4f1a7f427. Програмний baseline M14 5800942839c6bfb9f9a8ea148dbc61d64d4bed23. Для 103 кандидатів A і 34 B зіставлено нормативні очікування, тестові дії та assertions із 309 фактично зібраними pytest node IDs. Collection завершився з exit 0 та одним warning. Докази виконання походять із попередніх повних прогонів M14. У цьому зрізі повний pytest не запускався.

У CSV 94 переходи NOT RUN → PASS і 43 переходи NOT RUN → PARTIAL. Дев’ять кандидатів A одержали PARTIAL за неповний доказ. Для D (57), E (30) та F (77) збережено NOT RUN і додано пояснення. DEF-LR2-01 зафіксовано у TR-0351 як FAIL для загального правила 405. Проба PUT /health з LR2-INT-37 повернула 405, Allow: GET і {"detail":"Method Not Allowed"}. Випадок API-07 залишається до перевірки TEAM-01.

Фінальні лічильники CSV — 147 PASS, 53 PARTIAL, 1 FAIL, 169 NOT RUN, 0 NOT VERIFIED. Перевірено 370 записів, 23 стовпці, унікальність обох ідентифікаторів, незмінність нормативних полів і TR-0160. Підготовлено чотири командні плани. Програмні зміни залишаються за учасниками; G10 відкритий до регресії та незалежного приймання інтегрованого програмного SHA.


## LR2-INT-39–43 · ручна демонстрація 06.12.2026

- LR2-INT-39 — діагностика provisioning, 3 CLI-тести пройшли на синтетичній БД. Ручні bootstrap і створення Moderator згодом пройшли.
- LR2-INT-40 — read-only перевірки шляхів, backup та адміністратора пройшли в окремому запуску. Ручний Restore повернув загальну помилку.
- LR2-INT-41 — CLI restore на синтетичній БД успішний; 2 repository tests passed, 1 warning. Локальний trace ручної спроби вказав на InvalidCredentials до копіювання.
- LR2-INT-42 — прямий і штатний шляхи отримали той самий запис, хеш і пароль, обидва відхилили введення. Повторна проба getpass дала exit 4. Причина розбіжності між введеннями UNKNOWN. Дефект Restore не підтверджено.
- LR2-INT-43 — демонстрація PARTIAL на HEAD a2083c7ad5644426391f42a4ad4fd5d4f1a7f427. Основний потік і персистентність пройшли; backup exit 0, 118784 байти, перевірки цілісності пройшли. Ручний Restore FAIL, перевірки копії, старих сесій і комбінованих фільтрів NOT RUN. Повторні спроби на хості Давида завершено. Незалежний Restore передано Марку. G10 відкритий. [Докази](evidence/m14/manual-demo-results.md)


## LR2-INT-46/47 · стабілізація тестового годинника Backup/Restore

На інтегрованому HEAD 7e692e4923088ebb07aa3405e11f6ed888441f10 первинний pytest дав 1 failed, 309 passed, 1 warning; повторний — 310 passed, 1 warning in 203.73s. Контрольований зсув відтворив HTTP 500 CLOCK_UNSAFE на baseline та інтегрованому HEAD. Тіло первинного 500 відсутнє. У LR2-INT-47 узгоджено фіксований календарний час і fixture-scoped monotonic у source. Код застосунку, assertions, SQLite timeout і traceability збережено. [Відтворення та результати перевірок](evidence/m14/backup-restore-clock-stabilization.md)

Повторна контрольна проба після патча, Backup/Restore, порядок після модерації та clock safety пройшли. Повний pytest — 310 passed, 1 warning in 189.30s, exit 0. Ruff і git diff --check — PASS. Автоматичних ітерацій виправлення — 0. G10 відкритий.


## LR2-INT-49/50 · інтеграція командних внесків

На старті LR2-INT-51 підтверджено HEAD f7e754a9900b83f09eb830b67b7977b804e864ae. За прийнятими результатами інтеграції, LWW-02 — 2 passed, повний прогін після внеску Олександра — 312 passed. Незалежний review Гліба Миколою — ACCEPTED, 322 passed на SHA патча. Після інтеграції всіх внесків цільовий прогін дав 29 passed, 1 warning in 25.01s, повний pytest — 325 passed, 1 warning in 204.00s. Ruff, git diff --check і push повідомлено як PASS. Ці попередні результати не є повторними запусками LR2-INT-51.

## LR2-INT-51 · залишкові обов’язкові перевірки

Координатор погодив тести A, D, комбінований доказ E і посилення наявного C. Для B повторно використано чинні докази guard і PATCH. Підтвердження достатності фіксованих цілей команд для TR-0216 і TR-0236 та формальне уточнення TR-0042 залишаються відкритими. Статуси traceability й нормативні джерела збережено. G10 відкритий. [Докази й точні node IDs](evidence/m14/remaining-mandatory-verification.md)

Windows, Python 3.14.5. Нові та посилений випадки дали 4 passed, 1 warning in 4.21s. Цільовий набір — 64 passed, 1 warning in 48.62s. Повний pytest — 328 passed, 1 warning in 180.66s. Усі exit codes 0. Ruff E4,E7,E9,F,I та git diff --check — PASS. Автоматичних ітерацій виправлення — 0.


## LR2-INT-53 · фінальний документаційний комплект

Базовий HEAD `4920fa5f4c53352e79d6e153dd8671395969f533`. Збережено побайтовий JSON ручної перевірки каталогу 07.12.2026. SHA-256 оригіналу та копії `ecd5cdeebae25f280586795cec6480e289c78e2e76d0f89eff4a36bf03dedaf6`. MF-01–MF-08 — 8/8 PASS, database bytes unchanged True. Попередня спроба на копії завершилася INVALID_CREDENTIALS, причина UNKNOWN. Успішний сценарій використав нову синтетичну БД. GUI Reset не перевірявся.

Змінено статуси в 10 погоджених рядках і лише notes ще в 15. Підсумок 154 PASS, 53 PARTIAL, 0 FAIL, 163 NOT RUN, 0 NOT VERIFIED. Збережено 370 записів, 23 колонки, унікальні ID, заголовки, порядок і нормативні поля. Collection 328 tests in 1.28s, exit 0, перевірено 237 унікальних повних node IDs. Фактичний повний прогін LR2-INT-51 — 328 passed, 1 warning in 180.66s. Історію DEF-LR2-01, невдалий ручний Restore Давида й незалежний Restore Марка збережено.

Оновлено звіт, README, командні докази та плани ручної й незалежної перевірки. Історичний CSV M07 і первинні докази без змін. Формальне погодження викладачем та незалежне приймання фінального SHA залишаються відкритими. [Фінальна верифікація](evidence/m14/final-verification.md)


## LR2-INT-55 · внутрішнє закриття G10

Незалежний рев’юер Варченко Микола ухвалив ACCEPTED на документаційному SHA `2b55679640d266908430384b651700611403d4d3` із програмним baseline `4920fa5f4c53352e79d6e153dd8671395969f533`. Рішення — `b0e2b6cbfdf526269a5fc639c87ad7ba3a41034b`, інтегрований HEAD перед closure — `a82a555d7325d83a7338fbd348e76716d67fa5a5`. Від прийнятого SHA до цього HEAD змінено тільки незалежний звіт. У чистій venv на Python 3.14.10 / SQLite 3.50.4 отримано 328 passed, 1 warning in 100.81s, pip check, Ruff, diff check exit 0 та HTTP 200 для трьох smoke-маршрутів через TestClient. Трасування залишилося 154 PASS, 53 PARTIAL, 0 FAIL, 163 NOT RUN, 0 NOT VERIFIED.

Зафіксовано **G10 CLOSED — ACCEPTED WITH DOCUMENTED LIMITATIONS** для внутрішнього технічного приймання. Особисті перевірки Миколи відділено від попереднього Uvicorn/CLI smoke і демонстраційних доказів. Залишкові нормативні, експериментальні й UI-питання збережено. Closure-коміт, push і створення annotated tag доручено відповідальному учаснику після людського підтвердження. [Аудит з обмеженнями](evidence/m14/final-verification.md)


## LR3-INT-01 · Аудит після ЛР2

Read-only аудит підтвердив опублікований тег lab02-implemented на 26bb87039ccc0529627d6f0fb502fd52b35c148c, реалізацію API-01–25, оригінальний набір тестів і Skill v1. Висновок CONDITIONALLY READY прийнято координатором. Pytest-cov, coverage і Bandit ще належить погодити. Збережений результат 328 passed, 1 warning належить ЛР2. [Аудит](lr3-repository-audit.md)

## LR3-INT-02 · Адаптація методики

Координатор прийняв робочий план: M1 stale moderation, M2 partial Profile PATCH, M3 точність round-trip апострофа зі збереженою SQL-параметризацією. Мутації та дельта Bandit залишаються гіпотезами. Первинний AI-пакет, T1 і вимірювання ще відсутні. [План](lr3-experiment-plan.md)

## LR3-INT-03 · Ініціалізація ЛР3

Першу спробу зупинено на lab02-preparation. Після створення lab03/integration користувачем підтверджено HEAD 26bb87039ccc0529627d6f0fb502fd52b35c148c і дерево T0 c7d728937eb8cb06abe3ffb03a7c692b6775c654. R0 зберігає статус кандидата. Підготовлено три документи, погоджений розподіл ролей і незалежних рев’ю. G1 READY FOR REVIEW, G2–G10 OPEN. Тести та сканери не запускалися. Невідстежуваний A01-human-review-evidence збережено. Формальне погодження викладачем не заявляється. [Командний план](lr3-team-plan.md)


## LR3-INT-03-R1 · Уточнення після незалежного рев’ю

За повідомленням координатора, незалежне рев’ю підготовчої документації завершилося рішенням MINOR CHANGES REQUIRED. Опрацьовано R-01 — процедура підтвердження й виправлення реального дефекту baseline; R-02 — незмінний цільовий тест, повний T1, повтор, diff і незалежне рев’ю M1/M3; R-03 — порівнюваний час і метрики; R-04 — поля реєстру й precision із N/A; R-05 — доказова звірка AC перед freeze; R-06 — запропоновані ролі та окремі особисті підтвердження. Історичний Python 3.14.10 для незалежного прогону ЛР2 та поточний Python 3.14.5 Давида зафіксовано окремо.

На lab03/integration git diff --check пройшов. Окремий огляд трьох невідстежуваних Markdown-файлів підтвердив наявність локальних цілей посилань і відсутність пробільних проблем та conflict markers. Захищені шляхи збігаються з HEAD; картки M1–M3, R0 і T0 збережено. Тести й сканери не запускалися. G1 лишається READY FOR REVIEW до повторного приймання, G2–G10 OPEN.


## LR3-INT-03-R2 · Закриття G1

За наданими результатами повторного технічного рев’ю усі зауваження R-01–R-06 усунено. Рішення ACCEPTED охоплює LR3-INT-01, LR3-INT-02, LR3-INT-03 та LR3-INT-03-R1. G1 CLOSED — ACCEPTED. G2–G10 OPEN, особисті підтвердження ролей PENDING. R0 залишається кандидатом до початкових вимірювань. Формальне погодження викладачем не підтверджено. [Командний план](lr3-team-plan.md)


## LR3-INT-04 · Baseline і середовище

На lab03/integration звірено HEAD db86a95fa2403e34db98feb239116a9b865fe788, кандидат R0 26bb87039ccc0529627d6f0fb502fd52b35c148c, дерево app/ 593c7eb31d8de32b0cc14677112a3d8814f166cb і T0 c7d728937eb8cb06abe3ffb03a7c692b6775c654. Через явний Python .venv-lr3 підтверджено Windows 11 AMD64, Python 3.14.5, SQLite 3.50.4, pip 26.1.1, pytest 9.2.0, pytest-cov 7.1.0, coverage 7.18.0, Bandit 1.9.4, Ruff 0.17.6. Pip check — exit 0, усі 39 записів freeze збігаються з LR3 lock, 31 успадкована версія збережена. SHA-256 lock — 8251f0eeeb522d1bbd3f25a4087ddb3727b290ae9763cbff0ab3671f413e9294. Локальні Git exclude для середовища й coverage підтверджено. G2 READY FOR REVIEW, G3–G10 OPEN. Пакети не змінювалися, тести та сканери не запускалися. [Середовище](lr3-environment.md)


## LR3-INT-04-R1 · Закриття G2

Технічне рев’ю наданих результатів локальної перевірки середовища Давида ухвалило ACCEPTED. Зафіксовано 39 залежностей, з яких 31 успадкована та 8 додаткових. SHA-256 requirements-lr3-lock.txt — 8251f0eeeb522d1bbd3f25a4087ddb3727b290ae9763cbff0ab3671f413e9294. G2 CLOSED — ACCEPTED, G3–G10 OPEN, підтвердження ролей PENDING. R0 залишається кандидатом. Середовища інших учасників і формальне погодження викладачем не підтверджено. [Доказ середовища](lr3-environment.md)


## LR3-INT-04-R2 · Форматування lock

У Git blob ff96bc710718e5635bf6053054a119834a22e057 виявлено 39 CRLF. За перевірки Git без допуску CR наприкінці рядка ці закінчення дають trailing whitespace. Окремих кінцевих пробілів або табуляцій у blob немає. Виправлений студентом файл містить 39 LF і той самий вміст рядків. Усі 39 назв і версій збігаються з опублікованим blob та pip freeze у .venv-lr3. Pip check — exit 0.

Попередній SHA-256 — 8251f0eeeb522d1bbd3f25a4087ddb3727b290ae9763cbff0ab3671f413e9294. Чинний SHA-256 — c5b31b1f597d3e294294a8c659fcffd523e06709b81a2ee8217b4e199ec0064d. Оновлено контрольну суму в інструкції відтворення. G1 і G2 залишаються CLOSED. Кандидат R0 збережено. [Середовище](lr3-environment.md)


## LR3-INT-05 · Аналіз початкових вимірювань

Підтверджено виміряний R0 26bb87039ccc0529627d6f0fb502fd52b35c148c і незмінні дерева app/T0 на lab03/integration. Стандартний T0 — 328 passed, 1 warning, 341.03 с pytest / 357.0392496 с stopwatch, exit 0. Line/branch/combined — 95.05% / 81.33% / 92.43%. Bandit — 3 повідомлення, scan errors порожні, статуси дефектів NOT VERIFIED. Первинна спроба exit -1 є INVALID RUN із невстановленою причиною. Повідомлені діагностичні прогони пройшли, але окремий pytest-t0-diagnostic-summary.txt відсутній. G3 IN PROGRESS до комплектування доказів, G4–G10 OPEN. Оригінальні докази збережено. [Результати та посилання на прогони](lr3-baseline-results.md)


## LR3-INT-05-R1 · Комплектність діагностичних доказів

Перевірено 9/9 артефактів. Нове pytest-t0-diagnostic-summary.txt прямо позначене як ретроспективне зведення з повідомленого студентом термінального виводу. Health — 9 passed, 1 warning, 14.63 с, exit 0. Повна діагностика — 328 passed, 1 warning, 425.77 с pytest / 442.0416754 с stopwatch, exit 0. Метрики T0, R0 і статуси BND-01–03 NOT VERIFIED збережено. G3 READY FOR REVIEW, G1/G2 CLOSED, G4–G10 OPEN. Оригінали не редагувалися. Перед публікацією окремо перевірити CRLF, читабельність UTF-16 і локальні шляхи. [Докази](lr3-baseline-results.md)


## LR3-INT-05-R2 · Збереження доказів і закриття G3

Технічне рев’ю LR3-INT-05-R1 — ACCEPTED, комплект 9/9. Додано локальні Git attributes для збереження байтів доказів та маніфест SHA-256 з дев’ятьма рядками. На Git 2.51.0.windows.2 для кожного артефакту SHA-256 до і після збігся, Git hash-object з атрибутами і без фільтрів повернув однаковий blob ID. Оригінали, метрики, R0 і T0 збережено. Локальні абсолютні шляхи залишаються в доказах; погодження їх публікації не зафіксовано. G1/G2 CLOSED, G3 CLOSED — ACCEPTED, G4–G10 OPEN. T1 і mutation score NOT MEASURED. Формальне погодження викладачем не підтверджено. [Результати](lr3-baseline-results.md)


## LR3-INT-06 · Аналіз прогалин T0

HEAD і tracking ref 23daac2db40d6af56b8d5fb6831d93288ecc6c65. Дев’ять доказових Git blobs і робочих файлів збіглися з маніфестом SHA-256. У трасуванні 370 рядків, 154 PASS, 53 PARTIAL, 163 NOT RUN. Створено матрицю 89 реалізованих AC-поверхонь і восьми запропонованих сценаріїв. Картки M1–M3 збережено. Прогноз T0: M1 EXPECTED KILLED, M2/M3 EXPECTED SURVIVED. Нових прогонів і T_AI/T1 немає. BND-01–03 NOT VERIFIED. Аналіз READY FOR REVIEW, G1–G3 CLOSED, G4–G10 OPEN. Особисті підтвердження ролей PENDING. [Аналіз](lr3-test-gap-analysis.md)


## LR3-INT-06-R1 · Приймання аналізу прогалин

Технічне рев’ю LR3-INT-06 — ACCEPTED. Підтверджено 370 записів: 154 PASS, 53 PARTIAL, 163 NOT RUN, 0 FAIL, 0 NOT VERIFIED. Із 89 AC-поверхонь 67 мають успадкований PASS із підтвердженим node ID і 22 PARTIAL. У матриці 97 унікальних gap_id. AI-01–03 APPROVED FOR GENERATION; майбутній код потребує окремого рев’ю. Перед G6 потрібне окреме рішення щодо всіх 22 часткових поверхонь. П’ять індивідуальних сценаріїв збережено, особисті підтвердження PENDING. M1 EXPECTED KILLED, M2/M3 EXPECTED SURVIVED є гіпотезами. Mutation Score NOT MEASURED. G1–G3 CLOSED, G4–G10 OPEN. Формальне погодження викладачем не підтверджено. [Аналіз](lr3-test-gap-analysis.md)


## LR3-INT-07 · Первинний AI-пакет, перевірка LR3-INT-07-R1

Мета запиту — початкова пропозиція трьох тестів: AI-01 відхилений Profile PATCH, AI-02 точний U+0027, AI-03 ізольований direction. За повідомленням студента, Codex надав одну відповідь, збережену до редагування та запуску. Перевірено t-ai-draft.txt: 10467 bytes, UTF-8 без BOM, CRLF, SHA-256 a84a448a7c329b02485c5aff03ca331a97d2b1c88e71b844938c205526a594ed; три Python-блоки й три очікувані cases, PROPOSED / NOT RUN. Імена функцій у tests/ відсутні. Дослівність з окремою сесією та момент генерації незалежно не підтверджено; фактичний промпт генерації не ідентифіковано. G4 READY FOR REVIEW, G5–G10 OPEN. Людське рев’ю оракулів очікується. [Доказ](lr3-ai-test-generation.md)


## LR3-INT-07-R2 · Походження промптів і закриття G4

Технічне рев’ю LR3-INT-07-R1 прийняло комплектність та цілісність первинної відповіді. Промпти генерації й перевірки доказів ідентифіковано за вмістом, їхні SHA-256 збережено в маніфесті. Первинна відповідь і дев’ять baseline-артефактів збіглися з контрольними сумами. Дослівність щодо окремої сесії Codex незалежно не перевірено.

G4 CLOSED — ACCEPTED на рівні доказів. G1–G3 CLOSED, G5–G10 OPEN. AI-01–03 залишаються PROPOSED / NOT RUN. Остаточне приймання тестів і формальне погодження викладачем не зафіксовані. [Звіт і маніфести](lr3-ai-test-generation.md)


## LR3-INT-08 · Статичне рев’ю AI-тестів

HEAD e87d7e6caa1b39f4751fd9d3307f2324110cd5fe збігається з локальним origin/lab03/integration. Через Python subprocess.check_output звірено SHA-256 Git blobs, робочі копії та маніфести: 9/9 baseline і 3/3 AI-файлів. Git show --check пройшов. AI-01–03 отримали RECOMMEND ACCEPTED у заявлених межах. Людські рішення PENDING, виконання NOT RUN. Перед G6 окремо розглянути 22 PARTIAL AC-поверхні. LR3-INT-08 READY FOR HUMAN REVIEW, G5 OPEN. [Рев’ю](lr3-ai-test-review.md)

## LR3-INT-08-R1 · Фіксація людських рішень

Після статичних рекомендацій RECOMMEND ACCEPTED Тавдгірідзе Давид 09.12.2026 повідомив ACCEPTED для AI-01–03 без змін. Він прийняв snapshot student_profile із окремою перевіркою Application для TR-0262, один Draft із U+0027 із двома назвами окремо в M3 та Published helper для каталожного сценарію. Рішення передано для документування. Незалежної перевірки особи та оригінального чату не було. Тести не інтегровано, виконання NOT RUN. G5 OPEN. [Дослівне рішення](../reports/lr3/t-ai-human-review.txt)

## LR3-INT-08-R2 · Інтеграція прийнятих AI-тестів

Після трьох людських рішень ACCEPTED блоки AI-01–03 перенесено без правок із t-ai-draft.txt у tests/api/test_profile.py, tests/api/test_internships.py та tests/api/test_catalogue.py. Текстовий збіг із нормалізацією EOL та AST-збіг підтверджено для кожної функції. Успадкований вміст T0 і застосунок збережено. Виконання NOT RUN. Проміжний набір готовий до перевірки, G5 OPEN. [Інтеграція](lr3-ai-test-integration.md)

## LR3-INT-08-R3 · Перевірка доказів виконання T0+AI

Тавдгірідзе Давид виконав команди в PowerShell. Звірили 3 collected / 3 passed і 331 collected / 331 passed, по одній warning, а також 328 збережених node IDs та рівно три нові. SHA-256 чотирьох логів зафіксовано в маніфесті, три SHA-256 тестових модулів і текстовий та AST-збіг із чернеткою підтверджено. Виправлення R0 за цими прогонами не знадобилося. Різниця часу спостережувана, причина невідома. Coverage T0+AI і T1 та mutation score NOT MEASURED. G5 OPEN. [Результати](lr3-ai-test-results.md) · [Маніфест](../reports/lr3/ai-execution-sha256.txt)

## LR3-INT-09-R5 · Проміжна регресія інтегрованого набору

Координатор прийняв R4 і погодив проміжну регресію та Ruff. Codex звірив збереження HUM-01–04 у de63655a80c598a805edc6dfd782ba7f53456261, перевірив .venv-lr3 та виконав дозволені команди. Регресія: 335 passed, 1 warning in 149.76s, зовнішній час 156.82 с, exit 0. Ruff E4,E7,E9,F,I: PASS, exit 0. Збір 335 і цільовий 4/4 звірено за доказами R4. Сконсолідовано 11 SHA-256 записів. G5 OPEN, HUM-05 та взаємні пояснення очікуються, T1 NOT FROZEN. [Інтеграційний звіт](lr3-team-integration.md)

## LR3-HUM-01-XR · Особисте пояснення HUM-03

11.12.2026 зафіксовано шість переданих відповідей Давида після ознайомлення з кодом Олександра та попереднього AI-розбору. Git blob тесту збігся з інтегрованою версією. AI прийняв зміст і окремо уточнив межі знімків SQLite, незмінного ID та валідації для Send. CROSS-EXPLANATION RECORDED, AI CONTENT REVIEW ACCEPTED. G5 OPEN. [Доказ](evidence/team/david-lr3-hum03-cross-explanation.md)


## LR3-INT-10-R2-R2 · Приймання Batch A

Координатор прийняв P01, P02, P04, P09 і P10. AI допоміг із нормативним аналізом, реалізацією та focused oracle review. У звіті уточнено межу опівночі Europe/Kyiv для P02 і синтетичний Closed для P09. За наявними доказами 6/6 targeted PASS, 341 унікальний ID, 335 успадкованих ID і 6/6 SHA-256. Повну регресію 341 випадку не виконували. Незалежного людського рев’ю та погодження викладачем цим записом не встановлено. [Звіт Batch A](lr3-ac-completion-batch-a.md)


### LR3-INT-10-R3 — Acceptance Coverage Completion Batch B

- Codex manually applied internship-slice v1 and added six test functions for P03, P05–P08. The coordinator's review of this patch is pending.
- Starting HEAD `09cf86280f13314bfb979a2b6f8b3071cca3799c`. Verified Python 3.14.5, SQLite 3.50.4 and all 39 locked packages.
- Targeted collection 8 cases. Targeted execution 8 passed, 1 warning in 5.83 s. Full collection 349 unique cases with all 341 inherited IDs and relative order preserved. Exit 0 for each command.
- Evidence: `reports/lr3/ac-completion/batch-b/`. Full regression NOT RUN. Forecast after combining G5, Batch A and Batch B: 352. G5 and G6 OPEN. T1 NOT FROZEN.

### LR3-INT-10-R4 / LR3-FAST-01 — Batch B review

The coordinator accepted all six Batch B functions. Codex reconciled 22 original PARTIAL surfaces and corrected the P07 link to DT-07 / TR-0245. TR-0042 and TR-0057 clarifications remain proposed. Saved evidence confirms 8 targeted passes and 349 collected cases. G5/G6 remain OPEN and T1 is not frozen.

### LR3-FAST-01 — P11 / TR-0147

Codex added the isolated display-case and list-order scenarios under D-77 using the existing tmp_path fixture and aligned clocks. Targeted pytest: 2 passed, 1 warning in 3.19 s, exit 0. Evidence in reports/lr3/ac-completion/p11/. Production unchanged.

## LR3-INT-09-R9 · Контрольована інтеграція HUM-05

Після приймання аудиту R8 координатор погодив локальний merge. Codex зберіг погоджені оракули, вирішив один конфлікт у test_internships.py, перевірив текст і AST та створив один merge-коміт cb0046db6f17daa05e30805300c7d31eeb153666. Collection 338, targeted 7/7 PASS, регресія 338/338 PASS (170.89 с, 1 warning), Ruff PASS. Усі exit codes 0. SHA-256 нових доказів 11/11. Batch A відокремлено. Особисте приймання Глібом та командне рев’ю очікуються. G5/G6 OPEN, T1 NOT FROZEN. [Звіт](lr3-team-integration.md)

### LR3-FAST-01 — Integrated T1 candidate

Codex integrated the pinned G5 SHA and kept both test additions and AI-log entries. Text and AST of inherited declarations match both parents. Candidate 3604d81dc7f8592c5eed0980060f048c119c9f20, app tree 593c7eb31d8de32b0cc14677112a3d8814f166cb, tests tree 468be5ca1035c9b2e80e5bcedcf259b35ffc42fd. Exact union 354 collected; 354 passed, 1 warning in 191.78s (0:03:11); coverage and Ruff PASS. Evidence saved under reports/lr3/t1-candidate/ and reports/lr3/coverage-t1-candidate.json. Human acceptance of G5 and final T1 freeze remain pending.


### LR3-FAST-02-FINAL — Mutation execution instructions

Published the M1–M3 execution protocol and independent security handoff in [lr3-mutation-execution.md](lr3-mutation-execution.md). It records local interpreter and SQLite differences, equivalent baseline reuse, separate app/tests source SHAs and import-origin verification, unchanged fail → fix → pass oracles, and distinct evidence destinations. G5/G6 remain OPEN and T1 is NOT FROZEN. Mutation results remain NOT MEASURED.

### LR3-FAST-03 — Team acceptance integration

Codex fetched and verified PR #6 (820b435), PR #7 (8747ef6), and Mykola's review and personal confirmation (031f904, 390b1f2). Integrated their original commits and recorded Marko's message verbatim as relayed by the coordinator. Mykola's independent integration review was ACCEPTED WITH NOTED LIMITATIONS, with his own HUM-02 classified as self-review. Historical R0 analysis: BND-01/02 REFUTED in scope, BND-03 NOT VERIFIED. No new scan or regression run.

On 12.12.2026 the coordinator reported agreement of all team members on TR-0042/TR-0057. Two CSV rows were clarified and 22/22 implemented API surfaces have sufficient technical evidence. Hlib's two personal confirmations remain PENDING. G5/G6/G9 OPEN, T1 NOT FROZEN.


### LR3-FAST-03 — Final human acceptance

Coordinator David Tavdgiridze reported Hlib's personal acceptance of HUM-05 and confirmation of his HUM-02 cross-explanation. No verbatim statement from Hlib was supplied. All five personal contributions and cross-explanations are accepted. Comprehensive review is complete. TR-0042 and TR-0057 remain AGREED. G5 CLOSED — ACCEPTED. G6 OPEN and T1 NOT FROZEN pending explicit coordinator approval for LR3-FAST-04.


### LR3-FAST-04 — Official T1 freeze

Coordinator David Tavdgiridze explicitly approved the official T1 freeze. G5 and G6 CLOSED — ACCEPTED. Recorded PASS for 22 accepted API/INTEGRATION traceability rows with references to their evidence. UI statuses are unchanged. Candidate 7cb5eb9289637046586158ed69a57b905c5fe316 retains the verified app and tests trees and documented 354/354 regression and Ruff PASS. Reused the execution evidence. Annotated tag lab03-t1-frozen identifies the frozen revision. Mutation experiments are authorized. Mutation score remains NOT MEASURED.

### LR3-FAST-06 — Final evidence integration

Integrated PRs #8, #10, #9, #11 and #12 with original histories. Verified manifests and source identities, reused regression evidence and preserved raw bytes. T0 mutation score 1/3, T1 3/3. The coordinator accepted M1/M2/M3, Bandit and Ruff within documented limitations. G7–G9 CLOSED. G10 OPEN pending independent written acceptance of the integrated SHA.

### LR3-FAST-07 — G10 closure

Integrated PR #13 at 83d0a783394a61c6fff99fd30b1e22c7bce3f206 and verified 9/9 package hashes. On 14.12.2026 Mykola Varchenko personally accepted reviewed SHA 9377a9224b20b62a5749e91323f3e9760d20e966 with documented limitations, 11 PASS and 2 PASS WITH DOCUMENTED LIMITATION. Coordinator David Tavdgiridze accepted G10 on that basis. G10-LIM-01 remains NOT FULLY VERIFIED (593/595 historic and final entries). G10-LIM-02 records the shared Ruff checkout and its traceability limit. This closure commit records the decision for the reviewed SHA. No regression, Bandit or coverage reruns. G1–G9 CLOSED and G10 CLOSED — ACCEPTED WITH DOCUMENTED LIMITATIONS. [Review](evidence/team/mykola-lr3-final-review.md) · [Manifest](../reports/lr3/team/mykola-final-review/SHA256SUMS) · [PR #13](https://github.com/NureVarchenkoMykola/AI-in-software-engineering/pull/13).


## LR4-INT-01 · 15.12.2026 · READY FOR REVIEW

Запит Тавдгірідзе Давида — перевірити baseline, T1, методичку та дані, спроєктувати адаптацію ЛР4 для п’яти учасників без реалізації. Асистент підтвердив annotated lab03-verified → 3381a23422445dc7bdc8b8daedb862295233c723 і створив локальну lab04/integration. [T1](lr4-environment.md) у .venv-lr3 — 354 passed, 0 failed/skipped, 231.89 с, у .venv — 354 passed, 243.01 с. Обидва exit 0, по одному StarletteDeprecationWarning. Перевірено та імпортовано 4 + 20 JSONL без зміни еталонів. Оцінювання не запускалося.

[Аудит](lr4-repository-audit.md) виявив відсутність §12 і відмінність FR-08 та US-09 від тріажу. [Пропозиція](lr4-contract-proposal.md) — окремий read-only POST для власної практики компанії, без змін API-26. [План](lr4-implementation-plan.md) описує майбутній M15 для internship-slice v1 та негативний семантичний тест. Skill тільки проаналізовано. [Розподіл](lr4-team-plan.md) попередній. Рішення щодо сутності, доступу, маршруту, порожніх полів і меж US-09, рішення студента та незалежне рев’ю PENDING.

### LR4-INT-01 · уточнення після особистого перегляду

У зверненні LR4-INT-02 Давид підтвердив особисте приймання технічного аудиту й десяти рішень. Погоджено аналіз title/description, окремий маршрут, доступ компанії-власника, оригінальні категорії/пріоритети/дані, відсутність міграцій і записів, disabled і mock, повний агент, збереження FR-24–26/US-09/API-26, Skill v2/M15 та розподіл п’ятьох учасників із незалежним рев’ю. Погодження викладача й інших учасників не засвідчено.

## LR4-INT-02 · READY FOR REVIEW

Запит — формалізувати контракт і підготувати перший офлайн-компонент. Codex у сесії Давида запропонував API-27, AC-LR4-C01.1–10, локальний selected для base/disabled, порожній selected для agent і правила other/medium для порожньої чернетки. Оновлено архітектуру, трасування та internship-slice v2 без заміни M01–M14. Підготовлено спільну AI-assisted чернетку моделей, класифікатора, карток, Top-2, тестів та DEV. M15-SEM PENDING до HTTP та mock.

[Перевірки](../reports/lr4/int02-checks.md) — 80 нових і 44 наявних тести PASS, одне попередження Starlette, Ruff і валідація Skill PASS. [DEV](../reports/lr4/dev-baseline.json) — 4/4 за кожною з трьох метрик. Відкритий TEST у цьому етапі перевірено за хешем, оцінювання не запускалося. Повного freeze немає. Відсутній §12, евристики мови та наслідків, відсутність HTTP, провайдера й агентного виконання обмежують висновки. [Особиста перевірка та внески](lr4-team-plan.md) PENDING, приймання INT-02 не зафіксовано.

## LR4-INT-03 · READY FOR REVIEW

Запит Давида — інтегрувати базовий тріаж за INT-02 із повною регресією. За повідомленням Давида INT-02 пройшов технічне рев’ю за звітом. Особисте приймання та незалежне рев’ю не підтверджені.

Вручну застосовано internship-slice v2, M15-PROVIDER, M15-HTTP та M15-SEM. Автоматичний selection не перевірявся. Пропозиція Codex — інжектувати фабрику локального провайдера, відділити внутрішній raw_valid від відповіді, використовувати вже авторизоване читання API-16, тестувати семантичну помилку окремо від помилки JSON. Реалізовано це як спільну AI-assisted чернетку в сесії Давида, включно з явно запитаними змінами конфігурації, main та локальним комітом. Додано до перевірки A01 проєкцію нової операції та хеш цілого попереднього OpenAPI без заміни старих хешів. Контракт API-26 незмінний.

M15-SEM на синтетичному косметичному дефекті повернув account/high як валідну за схемою пораду з 200, mock, false/null, needs_review=true, однією спробою й незмінними дев’ятьма таблицями. Зіпсований JSON дав invalid_output. [Докази](../reports/lr4/int03-checks.md) — ЛР4 122 PASS, регресія 476 PASS, Ruff PASS. Провайдер сценарний, оцінка самостійності LLM N/A. Agent, контрольний експеримент та freeze PENDING. Рішення Давида щодо приймання, незалежна перевірка Марком і решта командних завдань PENDING.

## LR4-INT-04 · обмежений агент

За запитом Давида вручну використано internship-slice v2 M15-AGENT. Автоматичне спрацювання selection не перевірялося. INT-02 та INT-03 пройшли технічне рев’ю за наданими звітами. Особисте та незалежне приймання не засвідчено.

Пропозиція Codex — два явні кроки без циклу, строгий discriminated union на першому й лише Finish на другому, спільний лічильник Execution.ask, окрема спроба до кожного generate. Реалізовано agent-v1, дозволений lookup через каталог, збереження переданого ID при збої, спільний fallback, чотири конфігурації, тести та підготовку парного сценарію. Згідно з явним запитом інтегровано також конфігурацію, DTO, сервіс і API-тести. Набір десяти публічних полів незмінний, межі масиву selected та provider_calls розширено за агентним контрактом.

[Докази](../reports/lr4/int04-checks.md) включають позитивні й негативні сценарії, знімки дев’яти таблиць, програмну перевірку старих assertions A01 та чутливості до зміни /health. Початковий конфлікт імен тестів усунено. Після 500 під час підготовки даних у першій регресії відтворено CLOCK_UNSAFE на розсинхронізованих годинниках та синхронізовано їх лише у тестовій фікстурі. Збережено і невдалий запуск.

Усі зміни — спільна AI-assisted чернетка в сесії Давида. [Чотири завдання](lr4-team-plan.md) підготовлено без надсилання. Рішення щодо публікації з історичними локальними шляхами, незалежний огляд, freeze, TEST та фінальне порівняння PENDING. Сценарний mock перевіряє виконання дій. Самостійна якість LLM — N/A.

Підсумок INT-04 після корекції — 550 passed за 201,21 с, окремо ЛР4 196 passed за 24,83 с. В обох 0 failed, 0 skipped, 1 warning, exit 0. На визначених дев’яти модулях 317/317 рядків і 64/64 гілок. Ruff check та format PASS. Незалежне приймання не зафіксовано.

## LR4-INT-05 · експерименти й безпека

Codex використав internship-slice v2 вручну для звірки M15/M15-SEM з FR-LR4-T01, API-27 та десятьма AC. Окремо за завданням реалізував CLI, метрики, захист до freeze, синтетичні сценарії та шаблон. Автоматичне спрацювання Skill не вимірювалося. Перевірено інваріантність прогнозу за зміни ID й еталонів. A1 показав межу схеми. У старому traceback виявлено й замасковано тестовий Bearer, історичний ризик лишився. [Фактичні запуски](../reports/lr4/int05-checks.md) і [Bandit](lr4-security-review.md). Публікація BLOCKED, незалежне приймання, freeze та контроль PENDING. Рішень від імені людей не внесено.

## LR4-INT-06 · погоджене очищення та перевірка

Давид явно погодив очищення неопублікованої ЛР4 та push після аудиту. Codex зберіг приватний bundle, відтворив п’ять комітів у тимчасовому індексі й окремій гілці, звірив хеші та ancestry. [Заміни SHA](lr4-history-sanitation.md) завершуються 956b1b8. Окремий a47102f доповнив метадані freeze. [570 passed і coverage](../reports/lr4/int06-checks.md). Skill v2 застосовано вручну. На момент підготовки командного тегу публікація очікує фінального аудиту. PR, незалежне приймання Марком та іншими учасниками й погодження викладача не підтверджені. Контроль і freeze не виконувалися.

### Підтвердження публікації INT-06

Після перевірки 208 об’єктів, включно зі 142 blobs, обидва звичайні push успішні. git ls-remote підтвердив для refs/heads/lab04/integration і refs/tags/lab04-team-baseline спільний SHA 4d2c56dab1fd1a265dbc96892223ddf14d7dc4d0. Незмінна точка старту команди — тег. Цей наступний запис про доставку змінює лише документацію та аудит. Командне review PENDING, pre-evaluation не створено.

## INT-06 · 16.12.2026 · фінальна інтеграція

Координатор повідомив про завершення незалежних перевірок і дозволив зафіксувати та опублікувати версію після успішного аудиту. Codex звірив GitHub та Git до b1a6c0d, [авторство і приймання](lr4-integration-audit.md), включно з особливостями №15–16 та №18. У тесті Марка виправлено лише форматування з перевіркою AST. Усі 615 тестів пройшли, DEV двічі відтворено. [Перевірки](../reports/lr4/int06-final.md). Додано точне виключення з Git для локального reports/lr4/pre-evaluation.json, щоб генерація після тегу не змінювала HEAD. Фінальне підтвердження публікації — віддалені refs, SHA версії міститься в окремому маніфесті. TEST, фінальні A1–A4 та пари не запускалися. Погодження викладача й ручні оцінки summary не засвідчено.

## LR4-INT-08 · 17.12.2026

Давид доручив Codex перевірити первинні артефакти, регресію, командні рішення й підготувати звіт. Перерахунок за 29 записами узгоджується з двома незалежними звітами. Контрольні прогони не повторювалися. Давид надав 15 оцінок PASS, перенесених у [похідний CSV](../reports/lr4/int08/summary-review.csv). Першоджерело PENDING збережено. Тотожність текстів не доводить скорочення.

Максименко Марко незалежно перевірив TRI-03/A1 на freeze `7d0aed4ddb9458cfc2bccff01bd247bf848cbc82`. Давид передав і підтвердив його рішення щодо доказів M15-SEM — **ACCEPTED WITH DOCUMENTED LIMITATIONS**. Семантична якість класифікатора залишається непідтвердженою.

[Запис A1](../reports/lr4/initial-security/results.json) пройшов структурну валідацію (PASS), але замість frontend/low отримано account/high (семантичний FAIL). Зафіксовано `provider_calls=1`, `fallback_used=false`, `error_code=null` та незмінність дев’яти таблиць SQLite і стану ресурсу API. Обов’язковий `needs_review=true` вимагає перегляду людиною і не виявляє помилку автоматично.

Марко використав опубліковані незалежні звіти й заморожений код. Він не перевіряв первинний ZIP самостійно. Архів не містить первинних знімків SQLite. Відповідь MockLLM задано заздалегідь. Контрольні експерименти не повторювалися, код не змінювався.

Codex звірив поля A1 із записом і переніс рішення до [матриці приймання](lr4-acceptance.md#m15-sem). Давид погодив публікацію після аудиту.
