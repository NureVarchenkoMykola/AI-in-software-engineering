# LR3-INT-06 · Аналіз прогалин тестування T0

## 1. Мета й метод

Зіставлено критерії ЛР1, прийняті до реалізації в ЛР2, із кодом R0, фактичними assertions T0 та збереженими результатами. Статичні прогалини, неповні оракули та невиміряні гіпотези обліковуються окремо. Skill v1 застосовано як read-only probe щодо коду й тестів. Цей звіт пропонує сценарії для погодження.

## 2. Перевірений baseline

`lab03/integration`, HEAD і локальний tracking ref `origin/lab03/integration` — `23daac2db40d6af56b8d5fb6831d93288ecc6c65`. R0 (`lab02-implemented`) — `26bb87039ccc0529627d6f0fb502fd52b35c148c`. Дерева app — `593c7eb31d8de32b0cc14677112a3d8814f166cb`, T0 — `c7d728937eb8cb06abe3ffb03a7c692b6775c654`. Skill v1 — `4fd42d5054321bf78ad4a139c9b3d6457a3c3706`. SHA-256 lock — `c5b31b1f597d3e294294a8c659fcffd523e06709b81a2ee8217b4e199ec0064d`. Усі 9 доказових Git blobs HEAD і робочі копії перевірено проти маніфесту через Python subprocess. `git show --format= --check HEAD` — exit 0.

## 3. Джерела доказів

[Вимоги](requirements.md), [API](api-contract.md), [архітектура](architecture.md), [трасування](traceability.csv), [звіт ЛР2](lab-02.md), [аудит](lr3-repository-audit.md), [методика](lr3-experiment-plan.md), [команда](lr3-team-plan.md), [середовище](lr3-environment.md), [результати baseline](lr3-baseline-results.md), [AI-журнал](ai-log.md), [Skill](../.agents/skills/internship-slice/SKILL.md) і [карта зрізів](../.agents/skills/internship-slice/references/slices.md). Для матриці зіставлено записи із [collection T0](../reports/lr3/pytest-t0-collect.log), а для кандидатів додатково перевірено фактичні assertions і код R0.

## 4. Поточні метрики T0

[Стандартний лог](../reports/lr3/pytest-t0.log): 328 collected, 328 passed, 0 failed/skipped/errors, 1 warning, 341.03 с pytest і 357.0392496 с stopwatch, exit 0. [Coverage JSON](../reports/lr3/coverage-t0.json): line 1941/2042 — 95.05386875612145%, branch 392/482 — 81.32780082987551%, combined 92.43264659270999%. 101 missing lines, 90 missing branches, 86 partial branches, 0 excluded. [Coverage log](../reports/lr3/coverage-t0.log) узгоджено. [Bandit JSON](../reports/lr3/bandit-r0.json): 3240 LOC, 3 findings, severity H/M/L 0/2/1, scan errors 0. [Маніфест](../reports/lr3/baseline-sha256.txt).

## 5. Traceability

370 рядків: 154 PASS, 53 PARTIAL, 163 NOT RUN, 0 FAIL, 0 NOT VERIFIED; інших статусів немає. За типами: 167 AC, 74 STATE_MATRIX, 54 TECHNICAL_CASE, 31 ERROR, 18 NFR, 15 DECISION_REVIEW, 10 RECOVERY, 1 SR_GAP. Фази: 265 рядків ЛР3/реалізація ЛР2, 60 окремих UI, 15 людських ЛР1, 21 core/AI ЛР4 та 9 UI ЛР4. Фаза й тип відображають різні аспекти; деякі NFR потребують експлуатаційної перевірки. API-26, відкладені AI-вимоги, UI Reset/Empty State, формальні погодження, production ACL і performance не є автоматичним backlog T1. NOT RUN означає відсутність зафіксованого виконання.

## 6. Матриця погоджених реалізованих AC

[CSV](../reports/lr3/test-gap-matrix.csv) містить 89 рядків типу AC фази «ЛР3 (реалізація ЛР2)» та вісім окремих сценаріїв. Матриця зберігає FR/AC/TR, API або модуль, точні посилання T0, характер доказу, залишок і підставу для подальшого рішення. 67 рядків мають успадкований PASS із розпізнаним T0 node ID, 22 — PARTIAL. Успадкований статус показує чинний обсяг доказу. Повнота всіх варіантів кожного AC перед freeze T1 потребує окремої звірки; збережений collection підтверджує наявність node ID, а не вичерпність оракула. Інші типи рядків включено до загального підрахунку, а релевантні технічні критерії наведено в сценаріях.

## 7. Coverage gaps

Використано масиви executed_lines/branches і missing_lines/branches разом із per-file summary. Нижче пріоритетні відсутні гілки й межі їх значення.

| Модуль | Line; branch | Прогалина та класифікація |
|---|---|---|
| app/services/applications.py | 184/211; 58/82 | Create: 293→294 та 301→302 — внутрішні інваріанти Published deadline/title; 311–318 — гілки storage conflict і повторної перевірки блокувальної пари. Окремий транзакційний тест лише за чітким оракулом; існуючі race/rollback докази зберегти. |
| app/services/internships.py | 182/191; 51/60 | 249→250 — захисна реакція для пошкодженого Rejected snapshot; 260→261, 296→299 — інваріант conditional write. Для T_AI пріоритет має доступна бізнес-поведінка, а не ін’єкція станів, яких штатний API не створює. |
| app/services/profile.py | 47/48; 7/8 | 25→26 — повторна перевірка ролі в сервісі. Зовнішня ізоляція має API-доказ; M2 частково стосується оракула для вже виконаної гілки, тому line coverage її не показує. |
| app/services/auth.py | 181/185; 28/32 | 168→169 — повторна звірка credentials; 206→207 — відмова при невдалому revoke; 222→223 і 234→235 — CLI role/password guards. Захисні або конкурентні гілки, не автоматичні кандидати T_AI. |
| app/api/internships.py | 298/319; 69/86 | Розгалуження команд і помилок transport, query та scoped lookup, зокрема 365–378. Не дублювати вже наявний контроль 405 і парний scoped 404. Перевага сценаріям із конкретним контрактним пріоритетом. |
| app/api/profile.py | 98/101; 25/28 | 106→107, 125→126 і 127→128 — протокольні guards read/PATCH. Прогалину M2 встановлено за persisted oracle в сервісі. |
| app/data/db.py | 26/29; 4/8 | 210→211, 222→223, 224→225 — startup/runtime guards для SQLite capability, FK і journal mode. Розглядати як окремий preflight, а не вимогу 100%. |
| app/config.py | 14/16; 2/4 | 14→15 і 21→22 — захист від каталогу або порожньої конфігурації. Окремий smoke/config scope. |
| app/security.py | 31/32; 1/2 | 32→33 — межа довжини нормалізованого email; інші рівні можуть відхиляти ввід раніше. Доступність через контракт потрібно довести перед тестом. |

## 8. Oracle gaps

T0 уже перевіряє status/code і рольову ізоляцію, наприклад `test_candidate_command_checks_scope_before_business_input` і `test_company_rbac_and_ownership`. Точні проєкції є в `test_draft_creation_and_exact_owner_projection` і в OpenAPI-тесті API-22/23. `test_submit_preserves_reference_and_records_timestamp_once` та `test_accept_rolls_back_if_history_or_notification_insert_fails` перевіряють persisted state, історію, timestamps і side effects. `test_patch_noop_and_omission_null_and_empty_semantics` та `test_save_draft_is_a_repeatable_no_op` перевіряють повторюваність/відсутність мутацій. Для списків і фільтрів здебільшого достатній точний набір ID та контракт відповіді. Додатковий persisted oracle потрібен для M2 через вимогу атомарності та для M3 через можливу розбіжність між input, response і фактичним записом. Доказ відсутності всіх побічних ефектів має обмежуватися пов’язаними таблицями, які операція може змінити.

## 9. Потенційна чутливість до M1–M3

| Картка | Гіпотеза T0 | Підстава |
|---|---|---|
| M1 | EXPECTED KILLED | `test_send_queue_rejection_and_resubmission` робить stale Reject revision 1 у новому Pending Review revision 2, очікує 409 STALE_REVIEW і рівність рядка/історії. |
| M2 | EXPECTED SURVIVED | `test_initial_profile_patch_omission_and_clear` передає null phone і після 422 виконує успішний повний PATCH. `test_invalid_patch_is_atomic` перевіряє інший рівень валідації, `test_write_failure_rolls_back` — SQLite fault/500. Окремої перевірки валідного phone-only запиту з незмінністю persisted phone та updated_at не знайдено. |
| M3 | EXPECTED SURVIVED | `test_draft_creation_and_exact_owner_projection` перевіряє звичайну назву. Не знайдено еквівалентного POST → owner GET → SQLite оракула для U+0027. Bandit не підтверджує точність збереження. |

Жодна клітинка матриці мутацій не виміряна. Визначення карток збережено за планом.

## 10. Попередні сценарії T_AI

| ID | Передумови та крок | Оракул і межа дублювання |
|---|---|---|
| AI-01 · високий | FR-05, AC-01.2/01.3, TR-0007/0008. API-06/05, `profile_app`, новий Student із null name/group/phone. PATCH лише валідного телефону. | 422 PROFILE_INCOMPLETE, GET і повний рядок незмінні, зокрема updated_at; без нового запису Profile. Відрізняється від null-phone T0 та учасницького API-09 workflow. Потенційно M2. |
| AI-02 · високий | FR-16/18, AC-07.1/07.10, TR-0044/0053. API-15/16, `management`, дві власні Draft зі звичайною назвою і `O'Brien Internship`. | 201/200, два різні ID, точний title в POST, GET та SQLite. Наявний звичайний Draft слугує контролем, новий оракул зосереджений на U+0027. Потенційно M3. |
| AI-03 · середній | FR-07, AC-03.2, TR-0018. API-07, `catalogue_app`, Published із точним і довшим direction. Викликати лише direction із trim/casefold. | 200 і точний набір ID. T0 перевіряє direction у AND-комбінації. Ризик дублювання низький за умови незалежного query. Зв’язку з мутаціями немає. |

## 11. Індивідуальні сценарії

Робочі пропозиції, особисті підтвердження залишаються PENDING.

| Учасник | Сценарій | Запропонований чужий тест для пояснення |
|---|---|---|
| Давид | H-01, TR-0053: API-16 і точні allowed_actions одного ID в Draft, Pending Review, Rejected, Published та Closed. | Сценарій Олександра H-03 |
| Микола | H-02, TR-0055/0269: stale **Approve** старої відомої редакції при новому Pending Review. 409, рядок та history незмінні. | Сценарій Давида H-01 |
| Олександр | H-03, TR-0370: очистити location у Draft, Send дає 409 INCOMPLETE_DRAFT без зміни ревізії/історії, відновити location й успішно надіслати ту саму практику. | Сценарій Марка H-04 |
| Марко | H-04, TR-0262: після відхиленого Profile PATCH створити допустиму Application, перевірити незмінність Profile і одну заявку з initial history. | Сценарій Гліба H-05 |
| Гліб | H-05, TR-0246: прийняти 2028-02-29, відхилити 2027-02-29 без запису, підтвердити допустимий минулий дедлайн на Send і expired Published. | Сценарій Миколи H-02 |

## 12. Перевірка дублювання

Наявний stale Reject залишено у T0. H-02 перевіряє іншу команду того самого guard, тому характеризує симетрію, а не незалежну гілку реалізації. H-03 зв’язує вже окремо перевірені PATCH і Send на одному записі. H-05 не повторює чинний випадок 2026-02-29 або окремий midnight test. AI-01 зосереджено на snapshot одразу після відмови; H-04 має окремий оракул взаємодії з наступним API-09. AI-02 і H-01 використовують owner GET з різними цілями: точність назви та дозволені дії. Під час review T_AI відхиляти еквівалентні assertions та фіксувати причину.

## 13. Security gaps

BND-01/02 (B608, app/data/applications.py:54 і :65) — NOT VERIFIED. Для майбутньої верифікації простежити походження _CANDIDATE_FIELDS як статичного фрагмента, окремо перевірити bind параметрів, межі API-22/23 та наявний privacy/RBAC доказ. BND-03 (B101, app/services/auth.py:151) — NOT VERIFIED. Перевірити джерело company_name і гарантії API/сервісу, а за окремим погодженням зіставити штатні outcomes для синтетичних даних у звичайному й оптимізованому Python. Поточний аудит не присвоює CONFIRMED або REFUTED.

## 14. Обмеження

Повторних прогонів, нового coverage, сканування чи перевірок на мутаціях не було. Реєстр доказів ЛР2 збережено. Матриця є статичним скринінгом і базою для звірки G6. Покриття рядків та гілок не встановлює виконання всіх AC.

## 15. Відкриті питання

Формальне погодження викладачем і особиста згода учасників залишаються відкритими. Тлумачення TR-0216, TR-0236, TR-0042 збережено. Для G6 потрібно переглянути залишки PARTIAL та достатність доказів для всіх погоджених реалізованих AC. Підсумковий аналіз Bandit і результати мутацій ще не виконані.

## 16. Рекомендації до LR3-INT-07

Технічне рев’ю LR3-INT-06 — **ACCEPTED**. Підтверджено 370 записів трасування: 154 PASS, 53 PARTIAL, 163 NOT RUN, 0 FAIL, 0 NOT VERIFIED. Із 89 реалізованих AC-поверхонь 67 мають успадкований PASS із підтвердженим node ID, 22 — PARTIAL. CSV містить 97 унікальних gap_id.

AI-01 (атомарність відхиленого Profile PATCH), AI-02 (точний round-trip U+0027) та AI-03 (ізольований точний direction filter) — **APPROVED FOR GENERATION**. Майбутній код потребує окремого рев’ю. Первинну відповідь зафіксувати на окремому етапі до редагування. П’ять індивідуальних сценаріїв збережено, особисті підтвердження — PENDING.

Перед freeze T1 окремо розглянути кожну з 22 PARTIAL AC-поверхонь і зафіксувати доказове рішення: додатковий тест, достатність чинного доказу або інший спосіб підтвердження. Сам перелік трьох AI-сценаріїв і п’яти індивідуальних сценаріїв не встановлює повноту погоджених AC.

M1 EXPECTED KILLED, M2 і M3 EXPECTED SURVIVED залишаються гіпотезами. Mutation Score — NOT MEASURED. G1–G3 CLOSED, G4–G10 OPEN. Формальне погодження викладачем не підтверджено.
