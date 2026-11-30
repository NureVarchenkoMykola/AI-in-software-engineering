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

### LR1-INT-03 — запис для ai-log.md

**Дата, модель/режим, учасник:** 27.11.2026, ChatGPT Plus (Auto), Варченко Микола. **Вхід:** сім вихідних DOCX, відповіді LR1-Q01–28 і LR1-OQ01–20, попередній LR1 Decision Log. **Мета:** формалізувати FR, зберегти 10 US/79 AC/7 NFR, доповнити погодженими рішеннями, не створювати код/ER/API. **Ключовий запит:** «Підготуй повноцінну першу редакцію функціональної частини документа requirements.md … Збережи всі 79 вихідних Acceptance Criteria …» (повний текст — фактичний чат).

**Отримано:** requirements.md, 27 FR, 10 US, 79 базових та 15 додаткових AC, 7 базових і 4 навчальних NFR, LR1-D-01–46, план корекції F/DEF. **Прийняте користувачем:** уточнення OQ-01–16 та P-01–07; SRS priority, normalized email/list, opaque sessions, CLI, 409 duplicate з залишковим ризиком, initial audit, atomic notification, performance protocol, backup. **Відкладене:** OQ-17–20; технічні механізми наступного етапу. **Відхилені альтернативи:** див. §8.4; не видавати варіанти обговорення за помилки AI.

**Спосіб перевірки:** програмно витягнуто текст SRS DOCX, перевірено унікальність ідентифікаторів і наявність усіх 79 дослівних AC у вихідному Markdown (виняток — сторонній заголовок AC-10.5); усі SR/AC мають FR-посилання; семантику перевірено аналітично, людське рев’ю не проведено. **Артефакт:** requirements.md (локальний файл для завантаження; ще не додано в Git). **Обмеження:** не виконано тести, не оновлено SRS/Figma/G1–G4, не перевірено репозиторій; внесок учасників не вигадано. **Наступний крок:** Data Contract, повні state matrices, PATCH, атомарність; людська перевірка та фіксація фактичних змін.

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

Підготовлено `architecture.md` v0.1: контекст і межі довіри, модулі API/Service/Data, 27 рядків трасування FR, ER 9/68, фізичні обмеження та індекси, шість sequence diagrams, технічні рішення, ADR-001/002, план тестування, 14 архітектурних ризиків. Оновлено requirements.md до v0.4 на основі v0.3, без скорочення нормативної бази; D-67–78 і CH-24–27 додано, попередні ID збережено.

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

Створено api-contract.md, requirements.md v0.5, architecture.md v0.2. 26 операцій (24 core, health, AI), 43 reusable schema definitions, 55 structural JSON Schema validations, 27/27 FR incl CLI. Програмно зіставлено §2–4 та матриці v0.4, ID FR/US/AC/D/CH, ER block, Mermaid count і ADR headers. Аналіз RBAC, error and TX consistency — AI review, не execution tests. 79/79 base AC повторно звірено з DOCX SRS (нормалізація пробілів і попередня редакційна корекція AC-10.5); 66 HTTP blocks, 50 JSON bodies з Content-Length перевірено програмно. 79 base AC, 15 additional, 9 tables/68 fields, 14 allowed edges unchanged. 88 D, 33 CH. DEF-08/09/10 fixed in specification; runtime verification pending.

#### Обмеження та подальша робота

Немає запуску FastAPI, HTTP calls, OpenAPI YAML validation, pytest/benchmark, Git commits, незалежного human review; Mermaid rendering не перевірявся. Повні промпти збережені у чаті; до репозиторію додати фактичний evidence/commit тільки після виконання. Індивідуальний внесок не встановлено. Next: traceability.csv, human cross-review, report/Git/video.

---

## LR1-INT-08 — Фінальна простежуваність та аудит

**Дата, модель/режим, учасник:** 29.11.2026, ChatGPT Plus (Auto), Тавдгірідзе Давид. **Вхід:** точні локальні файли requirements v0.5, architecture v0.2, API v0.1, SRS v1.1, методичка, G1–G4, LR1-INT-03–07, `Вставлений текст(6).txt` із результатами іншого AI-сеансу. **Запит:** «Не починай проєктування заново», сформувати повноцінний traceability.csv і шість артефактів, виправити FR-20, FR-01/04 та applicability помилок, перевірити весь комплект.

**Результат:** requirements v0.6, architecture v0.3, API v0.2, 370 рядків CSV, цей журнал і lab-01.md. FR-20 розширено до читання Closed, Create/Submit guards, Resume/Save без Submit, дозволених Withdraw/Company transitions; FR-01/04 зв’язано з AC-10.2/LR1-AC-04; COMMIT_OUTCOME_UNKNOWN вилучено з 12 GET, API-12 і API-26, залишено тільки для фактичних write commits. Редакційні корекції F8-01–04 — requirements §16.1, без нових бізнес-рішень D/CH. **Прийнято:** збереження 88 D, 33 CH, 27 FR, 94 AC, 11 NFR; core знаменник 24; UI окремо. **Уточнено:** SR-05 strict realtime залишається PARTIAL; формальне ID coverage не гарантує семантичної завершеності. **Спосіб перевірки:** Python csv повторно прочитано, перевірено унікальні trace/test IDs, відсутність дубльованих записів, referenced IDs, 49+25 матричних сценаріїв, 24/24 core chains та 27/27 full design chains; 79 AC зіставлено з DOCX, матриці та 9 Mermaid блоків збережено; 43 JSON Schema defs, 66 HTTP blocks, 50 JSON bodies/Content-Length, 52 named structural validations; аналітична звірка error scope, RBAC, source/FR/AC/API. Докази — requirements §16. **Обмеження:** не створено/запущено FastAPI/pytest/SQL/OpenAPI, не виміряно performance, Mermaid renderer не запускали, UI-перевірка відкладена; перехресне рев’ю команди виконано ([lab-01.md](lab-01.md) §5); усі програмні тести NOT RUN. **Commit:** `lab01-spec`.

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
