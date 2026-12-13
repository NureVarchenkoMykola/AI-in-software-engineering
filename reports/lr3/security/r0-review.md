# LR3 — Попередній аналіз Bandit R0

Дата: 2026-12-12. Учасник: Тимбота Гліб. Аналіз і матеріали підготовлено за допомогою Codex; особисте приймання Глібом та незалежне рев'ю Давидом ще не підтверджені.

## Обсяг і підстава

За дорученням користувача прочитано інструкцію Давида та проаналізовано **наявний історичний** звіт `reports/lr3/bandit-r0.json`. Нові сканування Bandit/Ruff, pytest, HTTP-запуски застосунку і мутаційні експерименти не виконувалися. Production code, tests, залежності та канонічні документи не змінено. Це частковий security handoff для R0, а не завершення G9 чи порівняння R0/M3/M3-fixed.

- R0: `26bb87039ccc0529627d6f0fb502fd52b35c148c`.
- R0 app tree: `593c7eb31d8de32b0cc14677112a3d8814f166cb` — перевірено через Git object.
- Документаційне джерело та основа окремої evidence-гілки: `5e8e18ac1d816c4aa94f0266d405e2dbdb0bed9f`, `lab03/t1-candidate` на момент читання.
- [Інструкція Давида на точному SHA](https://github.com/NureVarchenkoMykola/AI-in-software-engineering/blob/5e8e18ac1d816c4aa94f0266d405e2dbdb0bed9f/docs/lr3-mutation-execution.md), розділ «Тимбота Гліб — independent security handoff».
- Окрема робоча гілка: `lab03/hlib-security-r0`; зміни не внесені до HUM-05/PR #5.

Інструкція вимагає зберігати BND-01/02/03 як NOT VERIFIED щодо реальних дефектів **до незалежного встановлення**. Історичний baseline не переписано. Нижче два SQL-твердження отримали окремі, обмежені перевіреним кодом технічні рішення REFUTED після трасування та контролю параметризації. Це рішення поточного аналізу, не заднім числом людське приймання baseline. BND-03 залишається NOT VERIFIED як реальний дефект.

## Походження й цілісність baseline

Копії в цьому каталозі взято байт-у-байт з Git objects документаційного SHA: `bandit-r0.json`, `bandit-r0.log`, `baseline-metadata.txt`, `baseline-sha256.txt`. Для перших трьох перевірено відповідність історичному manifest; всі фрагменти коду у JSON збігаються з точним R0, включно з номерами рядків. Власні SHA-256 копій і blob IDs переглянутих source-файлів наведено в `r0-review-metadata.json`; увесь пакет має `SHA256SUMS`.

| Вхід | SHA-256 |
| --- | --- |
| bandit-r0.json | 7eca09294246baaffe26b94136030b3c936b3918223eb91d1d3e961e5d2b1fcd |
| bandit-r0.log | 1038e1a05b94f0962e4ef0e2604f392e2f7236b487d7b8d435694129e68b04bf |
| baseline-metadata.txt | 2df7a06ea3031c7ba867bc08761ca5fbaea1b522d2fac9e7a0c3afe39159527a |

Історичний scan: Bandit 1.9.4, Python 3.14.5, SQLite 3.50.4; команда за baseline: `python -m bandit -r app -f json -o reports/lr3/bandit-r0.json`. JSON generated_at: `2026-12-09T11:50:41Z`. Це метадані збереженого запуску, не новий локальний вимір.

Валідний JSON містить `errors=[]`, 3240 LOC, 3 findings, severity H/M/L = 0/2/1, confidence H/M/L = 1/2/0, `nosec=0`, `skipped_tests=0`. У логові exit 1 означає findings; PowerShell NativeCommandError обгорнув інформаційний stderr. Немає JSON scan errors, тому результат не класифікується як зірваний scan. Сам збіг hashes не є незалежним повторним скануванням.

## Реєстр і підсумок

Машинозчитувані повні записи: `findings-registry.csv` та `findings-registry.json`. Поля: ID, джерело, SHA коду, правило/локація, severity/confidence, твердження, статус факту сканера, статус дефекту, метод, докази, пояснення та рішення.

| ID | Правило / місце R0 | Severity / confidence | Статус дефекту | Пояснення |
| --- | --- | --- | --- | --- |
| BND-01 | B608, app/data/applications.py:54 | MEDIUM / MEDIUM | REFUTED у перевіреній функції | У f-string вставлено тільки літеральний список колонок; internship_id передано bind-параметром |
| BND-02 | B608, app/data/applications.py:65 | MEDIUM / MEDIUM | REFUTED у перевіреній функції | Список колонок сталий; internship_id і reference передано через `?`, не через SQL-конкатенацію |
| BND-03 | B101, app/services/auth.py:151 | LOW / HIGH | NOT VERIFIED як дефект | `assert` справді видаляється під оптимізацією, але він не є єдиною перевіркою company_name на публічному шляху |

Підтверджена кількість повідомлень — 3; доведені вразливості за цим аналізом — 0; спростовані в заданій області SQL-твердження — 2; нерозв'язане твердження про дефект — 1. Це не доказ відсутності інших дефектів або загальної безпеки. Precision не обчислювався через незавершену класифікацію BND-03.

## BND-01

[Точний код R0, рядки 5–6 і 51–60](https://github.com/NureVarchenkoMykola/AI-in-software-engineering/blob/26bb87039ccc0529627d6f0fb502fd52b35c148c/app/data/applications.py#L51).

`list_candidate_profiles()` формує SELECT через f-string. Єдина підстановка — `_CANDIDATE_FIELDS`: рядковий літерал, оголошений один раз на рівні модуля; пошук у всьому app/ R0 виявив тільки визначення і два використання. Це список семи дозволених полів, не дані запиту. Умова `a.internship_id = ?` отримує значення окремим tuple `(internship_id,)`; Draft відсікається сталою SQL-умовою.

Незалежний вузький контроль: обидві оригінальні repository-функції виділено з AST точного R0 без зміни тіл. На синтетичній SQLite `:memory:` звичайний id 101 повернув тільки його Submitted-кандидата, без Draft і без кандидата іншої стажировки. Значення `101 OR 1=1 --` залишилося одним bind-параметром, SQL-текст не змінився, результат порожній. БД не змінилась. Це контроль repository binding; виклик з рядком замість int навмисно перевіряє нижній шар поза типовим API-контрактом, а не досяжність такого id через HTTP.

Рішення: REFUTED щодо SQL injection через цю підстановку на R0; не змінювати production code і не додавати nosec/ігнорування. За зміни джерела `_CANDIDATE_FIELDS` потрібен новий аналіз. Не доведено безпеку довільного monkey-patching чи іншого коду.

## BND-02

[Точний код R0, рядки 63–70](https://github.com/NureVarchenkoMykola/AI-in-software-engineering/blob/26bb87039ccc0529627d6f0fb502fd52b35c148c/app/data/applications.py#L63).

`find_candidate()` використовує ту саму сталу проєкцію. Обидва зовнішні значення передаються як `(internship_id, reference)` до `WHERE a.internship_id = ? AND a.reference = ?`, без вставляння в текст SQL.

На синтетичній БД позитивний контроль знайшов APP-000001 тільки для його internship 101. Reference `APP-000001' OR 1=1 --` не знайшов рядка: він лишився даними, а не SQL-умовою; текст SELECT і tuple-параметри перевірено. Запит до internship 202 з reference першої стажировки також повернув None. Повний SQLite dump до/після збігся.

Рішення: REFUTED щодо зазначеного SQL injection на R0. Контроль не замінює повне HTTP/RBAC-тестування; відсутність ін'єкції тут не означає перевірку всього API-23.

## BND-03

[Assert у сервісі](https://github.com/NureVarchenkoMykola/AI-in-software-engineering/blob/26bb87039ccc0529627d6f0fb502fd52b35c148c/app/services/auth.py#L139), [API-модель і валідація](https://github.com/NureVarchenkoMykola/AI-in-software-engineering/blob/26bb87039ccc0529627d6f0fb502fd52b35c148c/app/api/auth.py#L47), [DDL company](https://github.com/NureVarchenkoMykola/AI-in-software-engineering/blob/26bb87039ccc0529627d6f0fb502fd52b35c148c/app/data/db.py#L49).

Факт Bandit підтверджено: у SignupService.signup() є `assert company_name is not None`; compile-only порівняння оригінального source з optimize=0/1 показує видалення LOAD_ASSERTION_ERROR. Модуль при цьому не імпортувався і не виконувався. Це доводить властивість assert, але не HTTP-обхід перевірки.

Трасування публічного шляху R0:

1. `CompanySignupRequest` вимагає company_name типу str; нормалізує trim і перевіряє довжину 1..200.
2. Discriminated union за role обирає модель до виклику сервісу; валідоване ім'я передається через run_in_threadpool. Student-шлях створює Profile, а не Company.
3. `accounts.insert_company()` використовує bind-параметри. `company.name` має NOT NULL і CHECK довжини 1..200.
4. Контекст UoW на винятку відкочує активну транзакцію; статично немає підстав прирівнювати видалення assert до збереження компанії з NULL. Це висновок з коду, а не новий execution proof rollback.

Водночас сервісна сигнатура допускає None, а прямий внутрішній виклик повз API може відрізнятися за типом винятку з/без оптимізації. Сам такий виклик не доводить зовнішню експлуатованість. Повний HTTP signup і прямий сервісний виклик під підтримуваним Python 3.14 з оптимізацією тут не виконувалися.

Рішення: залишити **NOT VERIFIED як реальний дефект**. Не називати B101 хибним фактом: assert і його видалення реальні. Не називати підтвердженою вразливістю без демонстрації порушеного інваріанта. Майбутня окремо погоджена перевірка може порівняти звичайний/оптимізований HTTP signup та атомарність відмови прямого invalid service call. На цьому етапі код і nosec не змінювати.

## Метод, виконання й обмеження

`review_r0.py` використовує тільки stdlib і читання Git objects. Він перевіряє hashes, JSON errors, збіг рядків source, походження SQL-проєкції; виконує лише дві відібрані repository-функції в локальній SQLite `:memory:` і компілює auth source без виконання. Тестова схема мінімальна й синтетична: це перевірка параметризації, не штатного application startup, всього DDL чи мутації. Файли реальних БД, мережа у контрольному скрипті, сесії та секрети не використовуються.

Фінальна команда аналізу: `python3 -B review_r0.py` у каталозі evidence. **Exit 0**, усі шість груп перевірок PASS; stdout/stderr збережено. Це не pytest PASS і не повторний scan Bandit. Системний Python 3.9.6 використано тільки для допоміжного stdlib-аналізу; точна версія SQLite/OS/архітектура — у metadata. Анотації двох виділених функцій відкладено compiler flag, їхні SQL-тіла й tuple-параметри не змінено. Такий запуск не кваліфікує середовище ЛР3, яке вимагає Python 3.14 і lock.

Під час підготовки раніше доступний Python 3.14 virtualenv не стартував через відсутню stdlib базового інтерпретатора; середовище не ремонтувалось. Початковий запуск helper на host Python також потребував відкладення union-анотацій; після цієї зміни фінальний контроль завершився успішно. Жоден із цих підготовчих збоїв не є результатом scan/pytest чи клітинкою мутаційного експерименту. Нові залежності не встановлювались.

## Що залишилось до фінального security handoff

- Отримати від координатора офіційний Freeze T1, а від Марка — точні M3/M3-fixed SHA й qualification evidence.
- Перевірити parent M3 = R0, parent M3-fixed = M3 та дозволений scope diff `app/data/internships.py`.
- В одному кваліфікованому Python 3.14 середовищі виконати зі сталою версією/налаштуваннями три нові Bandit scans R0/M3/M3-fixed; цей історичний review сам по собі не замінює порівняльний локальний R0 scan.
- Порівняти rule ID, relative location, severity, confidence та зміст; нульова delta M3 допустима й не означає відсутності поведінкового дефекту.
- Виконати Ruff для frozen T1 та M3-fixed + T1 за інструкцією; зберегти paired source metadata, оригінальні logs і SHA256SUMS.
- Отримати людське приймання рішень реєстру й окремо розв'язати BND-03, якщо це погоджено.

Фінальні порівняння, Ruff і приймання: **NOT RUN / PENDING**. Новий scan, мутації, виправлення, commit, push та PR у межах цього аналізу не виконувались.


## Продовження 2026-12-13

Після офіційного Freeze T1 виконано локальні порівняльні scans R0/M3/M3-fixed, фінальний Ruff і технічне рев'ю доказів Марка. Див. [фінальний звіт](final/final-summary.md) та [рев'ю M3](final/m3-independent-review.md). Кореневий findings registry тепер містить 9 прив'язок трьох логічних знаходок до трьох source SHA. Наведені вище дані та обмеження є історичним зрізом попереднього R0 аналізу, а не поточним статусом фінальних запусків.
