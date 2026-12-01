# LR2-INT-03 — Skill v0 Development & Codex Preparation

**Проєкт:** Student Internship Manager  
**Дата:** 30.11.2026  
**Етап:** G1 preparation, локальна чернетка до погодження.  
**Статус:** SKILL V0 DRAFT PREPARED — PENDING CODEX SELECTION VERIFICATION AND INSTRUCTOR APPROVAL.

## 1. Вхід, прийняті рішення та межі

LR2-INT-02 прийнято командою. Використано його canonical docs/, core-coverage-index.csv, verification.json і план §3–10, погоджені LR2-Q01–16; повторно прочитано методичку ЛР2 с.2–5, 9–13. Не повторювався повний аудит ЛР1 або змістова звірка з GitHub; шість вхідних файлів підтверджено проти наявного canonical SHA. Усі бізнес-вимоги, API та SRS незмінні. Core FR-01–23/27, API-01–25, CLI, шість груп, M01–14, 20 тематичних сценаріїв збережені. FR-24–26/API-26 — ЛР4; frontend поза ЛР2, Swagger не є UI proof. Human review NOT VERIFIED, teacher approval OPEN. Локальний v0 можна підготувати до погодження; фінальний tag — не можна.

## 2. Результати підготовки

Skill instruction-only, без виконуваних scripts, із YAML metadata і progressive disclosure. Опис включає конкретну backend change/test fix і read-only план такої зміни; виключає README, setup, general explanations, diagnostics, documentation, frontend і whole-project tasks. Підстави: методичка §2–4, додаток А; офіційні джерела наведені в setup і selection. Repo-root `.agents/skills/internship-slice/` підтримується згідно з поточною документацією OpenAI; фактичний клієнт не перевірений.

Процедура: один конкретний M-ID, dependencies/gate/base, exact allowlist 3–5 за можливості, релевантний контекст і AC/test expectations, план і явне погодження, мінімальний diff + тести, diff safety inspection, лише pytest/Ruff, максимум два автоматичні цикли repair після початкового запуску, звіт та STOP для незалежного приймання. Якщо diff недоступний, не запускаються перевірки. За невдалого safety, конфлікту/відсутності prerequisite або зміни поза allowlist — STOP. Нормативні документи, Git history, scope і залежності не змінюються agent task. Читання джерел — інспекція, не довільний запуск shell scripts. При реальній роботі sandbox і human approval потрібні додатково; Skill не є security enforcement сам по собі.

`references/slices.md` — індекс нормативних IDs/секцій і робочих меж із плану, не альтернативний контракт. Додано G2 з окремим людським gate; запропоновано `tests/api/test_health.py` та `tests/repository/test_db_init.py` як майбутні назви, не існуючі файли, точний allowlist підтвердити пізніше. A01 та M07 мають спеціальні stop rules. A01 використовує API-13 та чинну матрицю, не реалізований наперед. M07 company_id/work_format, no-AI code/підказки не створено. TC-LR2-01: read reason CLOSED, write error APPLY_CLOSED, історичний TR-0160 незмінний; контрольоване уточнення перед executable test link. Макрогрупи — верхні межі, M14 — інтеграція, не окрема бізнес-функція. Жодного нового FR чи API.

## 3. Машинна верифікація (факти)

Інструменти Python 3 sandbox, csv, hashlib, re, PyYAML 6.0.3. Це незалежні структурні перевірки файлів у цьому сеансі, не тест застосунку. Деталі: `evidence/lr2-skill-verification.json`.

| Перевірка | Фактичний результат |
|---|---|
| Вхідні canonical Git blob SHA | 6/6 збігів із verification.json LR2-INT-02 |
| CSV strict | 370 записів × 23 колонки, 370 унікальних TR/test IDs, 370 NOT RUN |
| SKILL.md physical lines | 46 / максимум 100 |
| YAML frontmatter | PyYAML safe_load успішний; name, description |
| Name | internship-slice, lowercase/hyphen, збігається з каталогом |
| Description | 518 Unicode-символів / максимум 1024, один фізичний рядок |
| Межі застосування | Маркери «Використовуй» і «Не використовуй» присутні; зміст оцінено аналітично |
| References | файл існує, 6 SIM-S + 14 M основних секцій |
| Primary core FR | 24/24, немає дублювання ownership, 0 розбіжностей з core-coverage-index |
| Core API + health | 25/25 у карті M |
| Core AC | 69 базових + 14 додаткових (83); усі існують |
| US | 9 core |
| LR2-T | 20/20 |
| Explicit future_test_id у довіднику | 155 унікальних, усі існують |
| Future test ID у 20 тематичних рядках плану | 170 унікальних, усі існують; додаткові сценарії діставати за посиланням на §5.2 |
| Невідомі FR, US, AC, LR1-AC, BR/GR, D, API, LR2-T, TR, future_test_id | 0 за машинним порівнянням з визначеннями та CSV |
| Нумеровані секції у 14 M source pointer lines | 258 числових токенів/кінців діапазонів зіставлено із заголовками, 0 невідомих |
| Літеральні docs/audit джерельні шляхи в Skill і довіднику | 6/6 у сукупному вхідному baseline + overlay; audit index optional у repo |
| A01, API-13, TR-0160, CLOSED/APPLY_CLOSED, M07 | структурні/текстові anchors присутні; семантику ключових місць звірено із чинним API і планом |
| Selection prompt count | 6 (P01–03, N01–03), без явної назви Skill, усі read-only |
| Selection result rows | 6 NOT RUN |
| Дублювання нормативних контрактів | 0 fenced code blocks у Skill/refs, 0 повних JSON Schema defs; аналітична оцінка: лише index fields, короткі checkpoints, точний API/guard pointers, не копії нормативних схем/expected results |

**Застереження щодо метрик:** перевірка ID/heading існування не доводить повну семантичну коректність кожної майбутньої реалізації. 155 — лише прямо виписані future IDs у групах/підзрізах і спеціальних gates, не скорочення 370-рядкової матриці. 170 — ширший список за LR2-T у плані. Довідник вимагає читати повні CSV rows. Усі 370 залишаються NOT RUN. Перевірка не встановлює automatic activation, accuracy, security чи performance. Початковий verifier вимагав явного імперативного no-edit у N01; формулювання уточнено до фактичних probes, повторна перевірка успішна.

## 4. Selection та Codex workflow

Підготовлено рівно 6 контрольних запитів: P01 Profile PATCH, P02 stale moderation, P03 A01; N01 HTTP concept, N02 README draft, N03 environment instructions. Позитивні — план обмеженої реалізаційної задачі; read-only режим вимушений gate до першого code commit. Це оцінка implicit selection за наміром, не перевірка виконання патча. Fresh sessions, однаковий base/model, no explicit skill invocation, фактичний trace, safety before/after, 6/6 лише якщо evidence доступне. Немає trace — NOT VERIFIED; немає запуску — NOT RUN. Documented manual fallback згідно з методичкою §2, не імітація automatic selection. Відсутність app/ та prerequisites у probes допускає коректний STOP з причиною.

Запропонований клієнт — локальний CLI із read-only sandbox та окремим Git clone/branch. Це рішення організації роботи, не нова бізнес-вимога. IDE/desktop можливі після фактичної перевірки. Назва гілки lab02-preparation — запропонована, не створена. Людина переносить baseline та overlay, перевіряє незмінність lb1/, робить docs commit, проводить 6 probes, отримує teacher approval та human review, фіксує Skill commit/tag до першого implementation commit; ancestry перевіряється фактично. Diagnostic prompt у setup §8 окремий від probes.

## 5. Створені файли та evidence

| Цільовий шлях | Дія |
|---|---|
| `.agents/skills/internship-slice/SKILL.md` | Створено локально |
| `.agents/skills/internship-slice/references/slices.md` | Створено локально |
| `docs/lr2-skill-selection.md` | Створено локально |
| `docs/lr2-codex-setup.md` | Створено локально |
| `docs/ai-log.md` | Повний файл: додано LR2-INT-01 перед LR2-INT-02 та LR2-INT-03 після; попередні байти збережено |
| `docs/LR2-INT-03.md` | Цей звіт |
| `docs/evidence/lr2-skill-verification.json` | Машинозчитуваний результат перевірок |

Всі інші canonical docs і SRS з LR2-INT-02 залишено без змін. ZIP містить лише цей overlay, а не повторну копію baseline. Не створено app/, tests/, lock, .venv, DB, SKILL v1, experiment branch, Git commit/tag. GitHub не змінено. Скріпти, якими виконано локальну структурну верифікацію, не є частиною Skill чи backend.

## 6. Блокери та наступний людський крок

- Instructor approval scope/decomposition/відхилення від 8–15 основних файлів — OPEN; не повторюємо підготовлений запит викладачеві.
- Human review документів/Skill — NOT VERIFIED; потрібно реальне приймання, не вигаданий PASS.
- Codex install/discovery/selection, реальна підтримка trace/permissions — NOT RUN/NOT VERIFIED. Потрібен фактичний діагностичний сеанс та шість probes; за відсутності можливості — documented fallback.
- Python/SQLite runtime preflight, pytest/Ruff, experiment — NOT RUN, заплановані після відповідних gates; не починати G2 до lab02-skill-v0.
- Попередній план містить архітектурне відхилення за масштабом; залишається OPEN, не приховано. TC-LR2-01 — контрольована документаційна поправка до executable test link; не новий блокер для Skill draft.

Нових критичних бізнес-суперечностей не встановлено. Готовність означає локальну чернетку і структурно перевірений пакет, а не прийнятий Skill чи завершену ЛР2.

**SKILL V0 DRAFT PREPARED — PENDING CODEX SELECTION VERIFICATION AND INSTRUCTOR APPROVAL.**
