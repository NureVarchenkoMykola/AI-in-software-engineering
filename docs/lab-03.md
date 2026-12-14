# Лабораторна робота №3. Student Internship Manager

Координатор — Тавдгірідзе Давид.
Стан звіту — **LR3 COMPLETED**. G1–G9 CLOSED. G10 CLOSED — ACCEPTED WITH DOCUMENTED LIMITATIONS.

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
| Mutation score | 1/3 · 33,33% | 3/3 · 100% | +66,67 в. п. |

Тривалість — фактичні виміри окремих запусків. Причину різниці не встановлено. Покриття рядків і гілок залишилося однаковим, а нові оракули розширили перевірені нормативні сценарії. [T1 coverage JSON](../reports/lr3/coverage-t1-candidate.json) · [Порівняння із provenance](lr3-ac-reconciliation.md)

## 16. Методологія мутаційного експерименту

Кожна незалежна гілка починається від R0 і містить одну погоджену поведінкову зміну. Startup та окремий behavior control кваліфікують мутацію на синтетичній БД. Незмінні T0 і T1 виконують на тому самому mutant app tree в ізольованих worktrees. Записують окремі SHA джерел app і tests, collection, exit code, тривалість, сирі логи й SHA-256. KILLED потребує падіння цільового оракула, яке пояснюється мутацією і відсутнє на R0. SURVIVED потребує повного валідного проходження. Startup, fixture, environment і collection failures роблять клітинку INVALID. [Протокол і команди](lr3-mutation-execution.md)

## 17. Матриця результатів M1–M3

| Мутація | T0 · результат, exit і pytest time | T1 · результат, exit і pytest time | Оракул |
| --- | --- | --- | --- |
| M1 | KILLED · 327 PASS, 1 FAIL · 1 · 103,93 с | KILLED · 353 PASS, 1 FAIL · 1 · 116,39 с | Успадкований test_send_queue_rejection_and_resubmission в обох наборах |
| M2 | SURVIVED · 328 PASS · 0 · 127,30 с | KILLED · 352 PASS, 2 FAIL · 1 · 142,25 с | AI-01 і HUM-04, частковий запис після 422 |
| M3 | SURVIVED · 328 PASS · 0 · 113,81 с | KILLED · 353 PASS, 1 FAIL · 1 · 126,08 с | AI-02, U+0027 перетворено на U+2019 |

Пакети підтверджують qualification усіх трьох мутацій. T0 — **1/3 = 33,33%**, T1 — **3/3 = 100%**, різниця **+66,67 відсоткового пункту**. Знаменник — три кваліфіковані мутації. Тривалості наведено для відповідних прогонів, між хостами вони не є контрольованим порівнянням.

| Мутація | Source SHA | Fixed SHA | Evidence SHA | Рецензент |
| --- | --- | --- | --- | --- |
| M1 | c88a45ea61cd86efd72e0c2bf2ffdd9d28d024aa | 2c8e3d6f87e09aa6a439d82e58212b04e66e454a | 543dde9160910c6a7517342f4139a883e2d94ef2 | Олександр · ACCEPTED |
| M2 | e78ad111efa7b0da25943999c96e7a61795c6244 | Не вимагався | e710c0f549b8300d624cb062a31110bde66837ab | Марко · ACCEPTED |
| M3 | 4731481284e323f5205e251ccfc81af618f7c5b2 | ab464ddb922145d7b4b2a8bcebd2acb173d0d0a2 | 2440b5f8a9dee635b68aa8801ad1691effbc75c0 | Гліб · ACCEPTED WITH DOCUMENTED LIMITATIONS |

[М1: звіт](../reports/lr3/mutations/m1/m1-report.md) · [М2: матриця](../reports/lr3/mutations/m2/matrix.json) · [М3: звіт](../reports/lr3/mutations/m3/summary.md)

## 18. Skill v1 та виправлення M1

Микола вручну застосував Skill v1 (4fd42d5054321bf78ad4a139c9b3d6457a3c3706), M05/SIM-S03, обмежив diff файлом сервісу й відновив revision guard. Target на R0 пройшов, на M1 упав на HTTP 200 замість 409, після fix двічі пройшов. Повні fixed T1 дали 354/354 за 112,48 і 119,64 с, Ruff PASS. Fixed app tree збігається з R0. Незалежний рецензент Олександр прийняв результат, маніфест 63/63. [Доказ](../reports/lr3/mutations/m1/m1-report.md) · [Приймання PR №9](https://github.com/NureVarchenkoMykola/AI-in-software-engineering/pull/9#pullrequestreview-6321952595)

## 19. Аналіз M2

Кваліфікаційні контролі R0 і M2 завершилися з exit `0`. В обох випадках PATCH повернув `422 PROFILE_INCOMPLETE`. GET і повний знімок SQLite дали змогу перевірити, чи відмова змінила профіль. [Код контролю](https://github.com/NureVarchenkoMykola/AI-in-software-engineering/blob/e710c0f549b8300d624cb062a31110bde66837ab/reports/lr3/mutations/m2/control.py)

| Ревізія | PATCH status/code | GET до/після | SQLite до/після | Доказ |
| --- | --- | --- | --- | --- |
| R0 | `422 PROFILE_INCOMPLETE` | Телефон `null → null` | Повний рядок збігся зі знімком до PATCH | [Лог R0](https://github.com/NureVarchenkoMykola/AI-in-software-engineering/blob/e710c0f549b8300d624cb062a31110bde66837ab/reports/lr3/mutations/m2/control-r0.stdout.log) |
| M2 | `422 PROFILE_INCOMPLETE` | Телефон `null → +380501234567` | Змінилися лише `phone_number` і `updated_at`. Час змінився з `00:00:00Z` на `00:00:01Z` за керованим годинником | [Лог M2](https://github.com/NureVarchenkoMykola/AI-in-software-engineering/blob/e710c0f549b8300d624cb062a31110bde66837ab/reports/lr3/mutations/m2/control-mutation.stdout.log) |

Базові прогони на R0 дали 328/328 PASS для T0 і 354/354 PASS для T1. На M2 перевірки AI‑01 і HUM‑04 впали на звірці профілю після відмови. Повторний цільовий прогін відтворив обидва падіння. Для відновлення атомарної межі перевірка повноти результуючого профілю має відхиляти PATCH до запису й `commit`. [Повний звіт M2](https://github.com/NureVarchenkoMykola/AI-in-software-engineering/blob/e710c0f549b8300d624cb062a31110bde66837ab/reports/lr3/mutations/m2/README.md) · [Цільовий прогін](https://github.com/NureVarchenkoMykola/AI-in-software-engineering/blob/e710c0f549b8300d624cb062a31110bde66837ab/reports/lr3/mutations/m2/target-mutation.stdout.log)

Технічне рев’ю прийнято координатором. Остаточне незалежне приймання M2 — **ACCEPTED**. Максименко Марко прийняв технічні результати й публікацію доказів та погодив збереження оригінальних логів і маніфесту SHA-256. [Остаточне рішення Марка в PR #8](https://github.com/NureVarchenkoMykola/AI-in-software-engineering/pull/8#pullrequestreview-6322367870)

## 20. Виправлення M3

На M3 звичайна назва збереглася, а апостроф U+0027 перетворився на U+2019 у POST/GET/SQLite. AI-02 виявив цільову зміну. Fix відновив незмінний title у bind-параметрі, SQL залишився параметризованим. Цільовий тест пройшов у двох послідовних успішних циклах після fix (2 і 3), повні T1 дали 354/354 за 116,87 і 117,82 с. Ruff PASS. Fixed app tree відповідає R0. Гліб прийняв M3 з документованими обмеженнями, маніфест 99/99.

**Обмеження:** первинні R0/T1 та full-fixed-1 мали нецільові падіння. Першопричини не встановлено. Їх виключено з mutation kills, доказів їх виправлення немає. Логи первинних прогонів збережено. [Доказ M3](../reports/lr3/mutations/m3/summary.md) · [Незалежне рев’ю](../reports/lr3/security/final/m3-independent-review.md) · [Особисте приймання](../reports/lr3/security/final/personal-confirmation.md)

## 21. Порівняльний Bandit

| Ревізія | Findings | HIGH/MEDIUM/LOW | Scan errors | Exit |
| --- | ---: | --- | ---: | ---: |
| R0 | 3 | 0/2/1 | 0 | 1 |
| M3 | 3 | 0/2/1 | 0 | 1 |
| M3-fixed | 3 | 0/2/1 | 0 | 1 |

Дельта findings — 0. Exit 1 означає, що сканер зареєстрував findings, а JSON підтверджує відсутність помилок сканування. Нульова дельта узгоджується з поведінковою природою M3 та збереженням SQL binding. [Точні SHA і тривалості](../reports/lr3/security/final/scan-summary.csv) · [Звіт і метадані](../reports/lr3/security/final/final-summary.md)

## 22. Фінальний Ruff

Frozen T1 на R0 app і Frozen T1 з M3-fixed app — **PASS**, exit 0 в обох прогонах з E4,E7,E9,F,I. [Frozen T1](../reports/lr3/security/final/ruff-frozen-t1.metadata.json) · [M3-fixed](../reports/lr3/security/final/ruff-m3-fixed-t1.metadata.json)

## 23. Реєстр AI findings

AI-твердження про тестові оракули документуються окремо від сканів Bandit. Спостереження AI-01 підтверджено частковим записом на M2, AI-02 — перетворенням символу на M3, AI-03 — уже прийнятим ізольованим тестом exact normalized direction на R0. Ці результати не утворюють вибірку для оцінювання precision. [Рев’ю AI-оракулів](lr3-ai-test-review.md)

BND-01/02 — REFUTED щодо двох перевірених SQL-запитів зі сталою проєкцією та зв’язаними параметрами. BND-03 — NOT VERIFIED як реальний дефект. Гліб особисто прийняв класифікацію в задокументованій області, координатор передав підтвердження й прийняв результати в тих самих межах. [Актуальний реєстр](../reports/lr3/security/findings-registry.csv) · [Підтвердження](evidence/team/hlib-lr3-findings-acceptance.md)

## 24. Обмеження експерименту

Результати стосуються трьох мутацій і реалізованої API-частини. UI має окреме трасування. Причини різниці виміряних тривалостей та первинних нецільових падінь M3 не встановлено. BND-03 залишається NOT VERIFIED. Для відтворення на Windows використано адаптований runner M1 з перевіркою app.main.__file__ та нормалізованого lock. Обидві версії runner збережено в пакеті M1. Історичні raw logs із CRLF, пробілами pytest та іншими форматними особливостями збережено побайтно. Формальне погодження викладачем і повна звірка з оригіналом методичних рекомендацій не підтверджені. [Адаптований план](lr3-experiment-plan.md)

## 25. Висновки

T1 виявив усі три кваліфіковані мутації, T0 — одну. Здатність виявляти ці дефекти покращилась на 66,67 відсоткового пункту за незмінних line і branch coverage. Виконання fail → fix → pass підтверджено для M1 та M3. Фінальні Bandit і Ruff задокументовано. G1–G9 CLOSED. G10 CLOSED — ACCEPTED WITH DOCUMENTED LIMITATIONS. [Контрольні етапи](lr3-team-plan.md)

### Незалежне приймання G10

14.12.2026 Варченко Микола особисто прийняв комплект на reviewed SHA `9377a9224b20b62a5749e91323f3e9760d20e966` із рішенням **ACCEPTED WITH DOCUMENTED LIMITATIONS**. Перевірено 13/13 пунктів: 11 PASS і 2 PASS WITH DOCUMENTED LIMITATION. Координатор Тавдгірідзе Давид прийняв рішення в зазначених межах. Новий пакет доказів на `83d0a783394a61c6fff99fd30b1e22c7bce3f206` звірено за 9/9 SHA-256. Релізний коміт додає приймання й документаційне закриття до перевіреного комплекту. Предметом незалежного рев’ю був саме reviewed SHA.

- **G10-LIM-01 — NOT FULLY VERIFIED.** У 23 історичних і фінальних маніфестах підтверджено 593/595 записів (99,66%): 587 на reviewed SHA і 6 за історичними комітами. Два записи лишаються UNRESOLVED за початковими шляхами. Актуальний HUM-03 та архівна копія зі старим SHA-256 підтверджені. Історичні маніфести збережено.
- **G10-LIM-02 — DOCUMENTED LIMITATION.** Метадані Ruff Frozen T1 і M3-fixed + T1 мають однакові cwd та app_import. Спільний checkout пояснено ідентичністю app tree. Обидва запуски мають exit 0, дерева збігаються. Незалежна простежуваність запусків за шляхами лишається обмеженою. Первинні метадані збережено.

[Незалежне рев’ю](evidence/team/mykola-lr3-final-review.md) · [Пакет доказів і маніфест](../reports/lr3/team/mykola-final-review/SHA256SUMS) · [PR №13](https://github.com/NureVarchenkoMykola/AI-in-software-engineering/pull/13)
