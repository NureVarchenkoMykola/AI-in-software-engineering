# Лабораторна робота №3. Student Internship Manager

Координатор — Тавдгірідзе Давид.
Стан звіту — **FINAL REPORT DRAFT READY — AWAITING MUTATION EVIDENCE**. G1–G6 CLOSED, G7–G10 OPEN.

## 1. Мета лабораторної роботи

Виміряти початкове покриття тестами, доповнити набір за вимогами з людським рев’ю AI-пропозицій, зафіксувати T1 і порівняти його здатність виявляти три контрольовані дефекти з T0. Для M1 і M3 окремо перевірити ланцюжок «падіння → виправлення → проходження». Для M2 довести наявність або відсутність часткового запису після відмови. [Адаптований експериментальний план](lr3-experiment-plan.md)

## 2. Проєкт і технологічний стек

Student Internship Manager підтримує реєстрацію, ролі та сесії, профілі студентів, каталог і модерацію практик, заявки, історію переходів і сповіщення. Стек — Python 3.14, FastAPI, Pydantic v2, SQLite через sqlite3, pytest, pytest-cov, coverage.py, Bandit, Ruff та Git/GitHub. [SRS](requirements.md) · [API](api-contract.md) · [Архітектура](architecture.md)

## 3. Команда та персональні внески

| Учасник | Прийнятий тестовий внесок | Роль у наступному етапі |
| --- | --- | --- |
| Тавдгірідзе Давид | HUM-01, координація baseline, інтеграції, трасування та freeze | Консолідація доказів і звіту |
| Варченко Микола | HUM-02, комплексне рев’ю інтегрованого кандидата | M1, Skill v1, відтворення і виправлення |
| Запорожець Олександр | HUM-03 | M2, доказ атомарності PATCH |
| Максименко Марко | HUM-04 | M3, точність тексту і виправлення |
| Тимбота Гліб | HUM-05, попередній аналіз історичного Bandit R0 | Порівняльний Bandit і фінальний Ruff |

Персональні SHA, оракули, походження матеріалів і докази приймання зведено у [командному звіті](lr3-team-integration.md) та [плані команди](lr3-team-plan.md).

## 4. Baseline R0 і T0

| Артефакт | Git SHA |
| --- | --- |
| R0 commit | 26bb87039ccc0529627d6f0fb502fd52b35c148c |
| R0 app tree | 593c7eb31d8de32b0cc14677112a3d8814f166cb |
| Original T0 tests tree | c7d728937eb8cb06abe3ffb03a7c692b6775c654 |

T0 — 328 успадкованих випадків з ЛР2. R0 є спільною реалізацією для порівняння T0 і T1. [Baseline та докази](lr3-baseline-results.md)

## 5. Середовище виконання

Основні прогони Давида виконано у Windows з окремою .venv-lr3. Python 3.14.5, SQLite 3.50.4, pytest 9.2.0, pytest-cov 7.1.0, coverage 7.18.0, Bandit 1.9.4, Ruff 0.17.6. Зафіксовано 39 залежностей, з яких 31 успадкована і 8 додаткових. SHA-256 чинного lock — c5b31b1f597d3e294294a8c659fcffd523e06709b81a2ee8217b4e199ec0064d. pip check кандидата — PASS. Особисті прогони учасників мають окремі метадані. Для кожної пари або трійки експериментальних версій використовують однакове локальне середовище. [Опис середовища](lr3-environment.md) · [Lock](../requirements-lr3-lock.txt)

## 6. Початкова регресія

Стандартний R0/T0 — 328 collected, 328 passed, 1 warning, 0 failed/skipped/errors, exit 0. Тривалість pytest 341,03 с, зовнішня 357,04 с. Діагностичний повтор зафіксовано окремо в ретроспективному зведенні. [Сирий лог](../reports/lr3/pytest-t0.log) · [Метадані](lr3-baseline-results.md)

## 7. Line та branch coverage T0

- Line coverage — **1941/2042 = 95.05386875612145%**.
- Branch coverage — **392/482 = 81.32780082987551%**.

Область вимірювання — app/. Для line використано виконувані рядки, для branch — зафіксовані переходи гілок. [Coverage JSON](../reports/lr3/coverage-t0.json)

## 8. Початковий аналіз Bandit

Історичний скан R0 зафіксував 3240 LOC, 3 findings, severity H/M/L 0/2/1, confidence H/M/L 1/2/0, 0 помилок сканування та exit 1. Подальший вузький аналіз спростував BND-01/02 у двох перевірених SQL-запитах зі сталою проєкцією та зв’язаними параметрами. BND-03 щодо реального дефекту лишається NOT VERIFIED. Історичний результат сканера й пізніша оцінка збережені окремо. [Bandit R0 JSON](../reports/lr3/bandit-r0.json) · [Попередній аналіз](../reports/lr3/security/r0-review.md)

## 9. Генерація тестів за допомогою AI

Первинний промпт задав три сценарії за FR/AC/TR, ізольовані fixtures та межі відповідальності. Збережено окремо промпт генерації, промпт перевірки доказів, необроблену відповідь і їхні контрольні суми. [Генерація і походження](lr3-ai-test-generation.md) · [Первинний промпт](../reports/lr3/t-ai-prompt.txt) · [Первинна чернетка](../reports/lr3/t-ai-draft.txt)

## 10. Рев’ю та приймання AI-сценаріїв

| ID | Прийнятий оракул | Людське рішення |
| --- | --- | --- |
| AI-01 | Phone-only PATCH неповного Profile дає 422 PROFILE_INCOMPLETE, GET і повний SQLite snapshot збережені | ACCEPTED |
| AI-02 | Точний U+0027 у назві Draft проходить POST → GET → SQLite | ACCEPTED |
| AI-03 | Direction окремо дає точний нормалізований збіг і відсікає довше значення | ACCEPTED |

Рішення Давида — 3 ACCEPTED, 0 MODIFIED, 0 REJECTED. Цільовий прогін 3/3 PASS, повний T0+AI 331/331 PASS. [Людське рев’ю](lr3-ai-test-review.md) · [Результати](lr3-ai-test-results.md)

## 11. Персональні людські сценарії

| ID | Оракул | Доказ |
| --- | --- | --- |
| HUM-01 | Точні allowed_actions одного Internship в досяжних станах | [Давид](evidence/team/david-lr3-hum01.md) |
| HUM-02 | Stale Approve старої відомої ревізії відхиляється без запису | [Микола](evidence/team/mykola-lr3-hum02.md) |
| HUM-03 | Неповна Draft відхиляється при Send, виправлення location дозволяє Send того самого ID | [Олександр](evidence/team/oleksandr-lr3-hum03.md) |
| HUM-04 | Відхилений PATCH Profile не блокує Create Application Draft і залишає Profile незмінним | [Марко](evidence/team/marko-lr3-hum04.md) |
| HUM-05 | Валідна й невалідна високосні дати та успішний Send після дедлайну | [Гліб](evidence/team/hlib-lr3-hum05.md) |

П’ять внесків додали сім випадків. Інтегрований G5 мав 338/338 regression PASS, 7/7 targeted HUM PASS і Ruff PASS. Усі п’ять внесків особисто прийнято. [Командний звіт](lr3-team-integration.md)

## 12. Взаємні пояснення учасників

Давид → HUM-03, Микола → HUM-01, Олександр → HUM-04, Марко → HUM-05, Гліб → HUM-02. Усі п’ять підтверджено. Походження формулювань і допомогу ШІ зафіксовано у відповідних доказах. Приймання Глібом HUM-05 та підтвердження HUM-02 передані координатором. [Командні докази](lr3-team-integration.md) · [Пояснення Марка](evidence/team/marko-lr3-hum04-acceptance.md)

## 13. Додаткове нормативне покриття

Batch A додав 6 випадків, Batch B — 8, P11 — 2. P11 перевірив окремо зміну лише написання та лише порядку елементів стека за D-77/TR-0147. TR-0042 розділяє повну persisted history та три поля HistoryEvent в API-11. TR-0057 уточнює відмову Moderator у Create/PATCH і успіх валідного Approve/Reject. Команда погодила обидва уточнення.

На freeze усі 22 переглянуті поверхні мають достатні докази в межах реалізованого API. CSV містить **176 PASS, 31 PARTIAL, 163 NOT RUN**, разом 370 записів. UI-сценарії оцінюються окремо. [Звірка оракулів](lr3-ac-reconciliation.md) · [Трасування](traceability.csv)

## 14. Формування та Freeze T1

T1 складається з 328 T0, 3 AI, 7 HUM, 6 Batch A, 8 Batch B і 2 P11. Збір підтвердив рівно 354 унікальні ID. Комплексне рев’ю Миколи — ACCEPTED WITH NOTED LIMITATIONS, 7/7 HUM PASS, 354/354 regression PASS, Ruff PASS, 12/12 manifest PASS. Його власний HUM-02 — авторська самоперевірка. Координатор явно погодив Freeze T1. [Рев’ю](evidence/team/mykola-lr3-integration-review.md) · [Метадані кандидата](../reports/lr3/t1-candidate/run-metadata.json)

| Артефакт | Значення |
| --- | --- |
| Frozen T1 commit | cdc855d527b829d3e01126769b393fabdd6f7daa |
| Annotated tag | lab03-t1-frozen |
| Tests tree | 468be5ca1035c9b2e80e5bcedcf259b35ffc42fd |
| App tree | 593c7eb31d8de32b0cc14677112a3d8814f166cb |

## 15. Порівняння T0 і T1

| Метрика на R0 | T0 | T1 | Спостережена різниця |
| --- | ---: | ---: | ---: |
| Пройшло випадків | 328 | 354 | +26 |
| Warnings | 1 | 1 | 0 |
| Line coverage | 1941/2042 · 95.05386875612145% | 1941/2042 · 95.05386875612145% | 0 в. п. |
| Branch coverage | 392/482 · 81.32780082987551% | 392/482 · 81.32780082987551% | 0 в. п. |
| Стандартний pytest, с | 341,03 | 191,78 | −149,25 |
| Зовнішня тривалість, с | 357,04 | 198,82 | −158,22 |
| Mutation score | NOT MEASURED | NOT MEASURED | — |

Тривалість — фактичні виміри окремих запусків. Причину різниці не встановлено. Покриття рядків і гілок залишилося однаковим, а нові оракули розширили перевірені нормативні сценарії. [T1 coverage JSON](../reports/lr3/coverage-t1-candidate.json) · [Порівняння із provenance](lr3-ac-reconciliation.md)

## 16. Методологія мутаційного експерименту

Кожна незалежна гілка починається від R0 і містить одну погоджену поведінкову зміну. Startup та окремий behavior control кваліфікують мутацію на синтетичній БД. Незмінні T0 і T1 виконують на тому самому mutant app tree в ізольованих worktrees. Записують окремі SHA джерел app і tests, collection, exit code, тривалість, сирі логи й SHA-256. KILLED потребує падіння цільового оракула, яке пояснюється мутацією і відсутнє на R0. SURVIVED потребує повного валідного проходження. Startup, fixture, environment і collection failures роблять клітинку INVALID. [Протокол і команди](lr3-mutation-execution.md)

## 17. Матриця результатів M1–M3

| Мутація | Mutant SHA / app tree | Qualification | T0, результат / exit / с | T1, результат / exit / с | Оракул і докази |
| --- | --- | --- | --- | --- | --- |
| M1 · stale Reject | PENDING | PENDING | NOT MEASURED | NOT MEASURED | PENDING |
| M2 · rejected PATCH | `e78ad111efa7b0da25943999c96e7a61795c6244` / `20ebfbd91bcc05b4c295092cea8b325dff7de89f` | PASS на R0 і M2 | SURVIVED · 328/328 PASS · exit `0` · 127,30 с | KILLED · 352 PASS, 2 FAIL · exit `1` · 142,25 с | AI‑01 і HUM‑04 виявили частковий запис після `422`. [Матриця й метадані](https://github.com/NureVarchenkoMykola/AI-in-software-engineering/blob/e710c0f549b8300d624cb062a31110bde66837ab/reports/lr3/mutations/m2/matrix.json) |
| M3 · U+0027 → U+2019 | PENDING | PENDING | NOT MEASURED | NOT MEASURED | PENDING |

Гіпотези з плану — M1 KILLED обома наборами, M2 і M3 SURVIVED на T0 та KILLED на T1. Фактичний mutation score для обох наборів — **NOT MEASURED**. Після кваліфікації зазначити окремо чисельник KILLED і фактичний знаменник валідних клітинок для кожного набору.

## 18. Skill v1 та виправлення M1

Skill internship-slice v1 — 4fd42d5054321bf78ad4a139c9b3d6457a3c3706. План передбачає ручне застосування M05/SIM-S03, вузький allowlist сервісу, safety review, відновлення revision guard та незалежне рев’ю fixed SHA. Статус виконання — **PENDING**. [Skill](../.agents/skills/internship-slice/SKILL.md) · [Процедура](lr3-mutation-execution.md)

| M1 доказ | SHA / фактичний результат | Артефакт |
| --- | --- | --- |
| R0 target PASS → mutant target FAIL | PENDING | PENDING |
| Fixed diff, Skill і незалежне рішення | PENDING | PENDING |
| Fixed target та full T1, перший і повторний прогін | PENDING | PENDING |

## 19. Аналіз M2

Кваліфікаційні контролі R0 і M2 завершилися з exit `0`. В обох випадках PATCH повернув `422 PROFILE_INCOMPLETE`. GET і повний знімок SQLite дали змогу перевірити, чи відмова змінила профіль. [Код контролю](https://github.com/NureVarchenkoMykola/AI-in-software-engineering/blob/e710c0f549b8300d624cb062a31110bde66837ab/reports/lr3/mutations/m2/control.py)

| Ревізія | PATCH status/code | GET до/після | SQLite до/після | Доказ |
| --- | --- | --- | --- | --- |
| R0 | `422 PROFILE_INCOMPLETE` | Телефон `null → null` | Повний рядок збігся зі знімком до PATCH | [Лог R0](https://github.com/NureVarchenkoMykola/AI-in-software-engineering/blob/e710c0f549b8300d624cb062a31110bde66837ab/reports/lr3/mutations/m2/control-r0.stdout.log) |
| M2 | `422 PROFILE_INCOMPLETE` | Телефон `null → +380501234567` | Змінилися лише `phone_number` і `updated_at`. Час змінився з `00:00:00Z` на `00:00:01Z` за керованим годинником | [Лог M2](https://github.com/NureVarchenkoMykola/AI-in-software-engineering/blob/e710c0f549b8300d624cb062a31110bde66837ab/reports/lr3/mutations/m2/control-mutation.stdout.log) |

Базові прогони на R0 дали 328/328 PASS для T0 і 354/354 PASS для T1. На M2 перевірки AI‑01 і HUM‑04 впали на звірці профілю після відмови. Повторний цільовий прогін відтворив обидва падіння. Для відновлення атомарної межі перевірка повноти результуючого профілю має відхиляти PATCH до запису й `commit`. [Повний звіт M2](https://github.com/NureVarchenkoMykola/AI-in-software-engineering/blob/e710c0f549b8300d624cb062a31110bde66837ab/reports/lr3/mutations/m2/README.md) · [Цільовий прогін](https://github.com/NureVarchenkoMykola/AI-in-software-engineering/blob/e710c0f549b8300d624cb062a31110bde66837ab/reports/lr3/mutations/m2/target-mutation.stdout.log)

Технічне рев’ю прийнято координатором. Остаточне незалежне приймання M2 — **ACCEPTED**. Максименко Марко прийняв технічні результати й публікацію доказів та погодив збереження оригінальних логів і маніфесту SHA-256. [Остаточне рішення Марка в PR #8](https://github.com/NureVarchenkoMykola/AI-in-software-engineering/pull/8#pullrequestreview-6322367870)

## 20. Виправлення M3

Перевірити звичайний title і апостроф у POST, GET та SQLite. Виправлення відновлює точний текст у зв’язаному SQL-параметрі. Передати M3 і M3-fixed SHA відповідальному за Bandit. Статус — **PENDING**.

| M3 доказ | SHA / фактичний результат | Артефакт |
| --- | --- | --- |
| R0 target PASS → mutant target FAIL | PENDING | PENDING |
| Fixed diff та незалежне рішення | PENDING | PENDING |
| Fixed target та full T1, перший і повторний прогін | PENDING | PENDING |

## 21. Порівняльний Bandit

Нові R0/M3/M3-fixed скани порівнюють в одному кваліфікованому середовищі за сталих версії, scope app/ і правил. Нульова дельта допустима. Історичний R0 наведено в розділі 8. Порівняльна серія — **NOT MEASURED**.

| Ревізія | SHA | Findings / severity / confidence | Scan errors / exit / с | JSON і лог |
| --- | --- | --- | --- | --- |
| R0 · новий скан | 26bb87039ccc0529627d6f0fb502fd52b35c148c | NOT MEASURED | PENDING | PENDING |
| M3 | PENDING | NOT MEASURED | PENDING | PENDING |
| M3-fixed | PENDING | NOT MEASURED | PENDING | PENDING |

## 22. Фінальний Ruff

Для перевіреного кандидата Ruff E4,E7,E9,F,I — PASS, exit 0. Frozen app/tests trees збігаються з перевіреними. Фінальний післяекспериментальний прогін — **PENDING**. [Лог Ruff кандидата](../reports/lr3/t1-candidate/ruff.log)

| Ревізія | SHA джерел | Результат / exit / с | Лог |
| --- | --- | --- | --- |
| Frozen T1 · фінальна перевірка | PENDING | PENDING | PENDING |
| M3-fixed × frozen tests | PENDING | PENDING | PENDING |

## 23. Реєстр AI findings

Післяекспериментальний реєстр AI-тверджень — **PENDING**. Первинні AI-тести та їх приймання зафіксовано окремо в розділах 9–10. Використовувати статуси CONFIRMED, REFUTED, NOT VERIFIED та розділяти джерела AI і Bandit. Якщо обчислюється precision, застосовувати TP/(TP+FP) для кожного джерела окремо, за нульового знаменника — N/A.

| ID | Джерело | SHA коду | Твердження | Статус | Метод, доказ і рішення |
| --- | --- | --- | --- | --- | --- |
| BND-01 | Bandit | R0 | B608, applications.py:54 | REFUTED у перевіреній області | Стала проєкція, bind internship_id |
| BND-02 | Bandit | R0 | B608, applications.py:65 | REFUTED у перевіреній області | Стала проєкція, bind internship_id і reference |
| BND-03 | Bandit | R0 | B101, auth.py:151 | NOT VERIFIED | Assert та попередня валідація розглянуті, реальний дефект не встановлено |
| PENDING | AI | PENDING | PENDING | PENDING | PENDING |

[Повний наявний security registry](../reports/lr3/security/findings-registry.csv)

## 24. Обмеження експерименту

Оцінка обмежена трьома погодженими мутаціями і реалізованою API-частиною. Покриття не поширюється на графічний UI. Різні локальні середовища учасників документуються, а порівнювані прогони одного експерименту проводяться в однаковому середовищі. Фінальне приймання, порівняльний Bandit, mutation score і причинний висновок про тривалість ще відсутні. Формальне погодження викладачем не підтверджене в наявних матеріалах. [Межі та методика](lr3-experiment-plan.md)

## 25. Висновки

T1 зафіксовано на спільному R0. Набір збільшився на 26 пройдених випадків і зберіг вихідні line/branch coverage. Людське рев’ю, взаємні пояснення та нормативна звірка дали підставу закрити G1–G6. Для остаточного звіту потрібні кваліфікація мутацій, повна матриця, виправлення M1/M3, порівняльні security-докази та незалежне приймання. **G7–G10 OPEN.**
