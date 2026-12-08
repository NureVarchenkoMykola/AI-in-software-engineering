# LR3-INT-01 · Аудит репозиторію перед ЛР3

**Рішення аудиту — CONDITIONALLY READY.** Програмний знімок придатний як кандидат R0. Для вимірювань ЛР3 потрібно погодити інструменти та чисте середовище.

## Git і докази

На момент LR3-INT-01 активною була `lab02-preparation`. Локальний HEAD, серверний ref і тег `lab02-implemented` вказували на `26bb87039ccc0529627d6f0fb502fd52b35c148c`. Під час LR3-INT-03 підтверджено той самий коміт на `lab03/integration`. Дерево T0 `c7d728937eb8cb06abe3ffb03a7c692b6775c654`. Tracked-змін перед ініціалізацією не було. Невідстежуваний `A01-human-review-evidence/` лежить поза baseline.

Теги ЛР1/2: `lab01-spec`, `lab02-skill-v0`, `lab02-ai-draft`, `lab02-skill-v1`, `lab02-implemented`. Ancestry підтверджує інтеграцію командних внесків `f54ad42`, `18ead08`, `60b7f6b`, `50a968f`, тестів `4920fa5` та незалежного приймання `b0e2b6c`. Гілки M07 A/B залишилися окремими; їхні предикати інтегровано за змістом. Код, тести та lock між `4920fa5` і тегом збігаються. [Внески](evidence/m14/team-contributions.md) · [Приймання ЛР2](evidence/m14/final-verification.md)

## Реалізація

| Зрізи | Фактичні поверхні |
|---|---|
| M01–M03 | API-02–06: Signup/Login/Logout, RBAC, власний Profile GET/PATCH; локальний staff CLI. |
| M04–M07 | API-07/08, API-14–21: Draft, PATCH практики, Send, модерація, Close, Published-каталог і AND-фільтри. |
| M08–M10 | API-09–13: Draft/Submitted, власні заявки, Resume/Save, Submit/Withdraw і history. |
| M11–M13 | API-22–25: проєкція кандидатів, переходи компанії, Dashboard, ідемпотентний Mark Read. |
| M14 | API-01 Health, ізольований Backup/Restore, maintenance CLI, транзакційні й clock guards. |

`app/main.py` реєструє маршрути `app/api/`. Internship переходить із Draft або Rejected через Pending Review до Published чи Rejected; Published можна закрити. Application має окремі Student і Company команди, перевірки очікуваного стану та атомарний запис Accepted разом із history і notice. `app/services/profile.py` та `app/services/internships.py` виконують merge і валідацію PATCH у write-транзакції. `app/data/uow.py` використовує read BEGIN, write BEGIN IMMEDIATE, явний COMMIT і rollback. `app/data/db.py` налаштовує foreign keys, DELETE journal і synchronous FULL. Репозиторії зв’язують SQL-параметри через плейсхолдери; зокрема Profile UPDATE і Internship INSERT. API-26 поза ЛР3. [Вимоги](requirements.md) · [Контракт](api-contract.md) · [Архітектура](architecture.md)

## T0, Skill та інструменти

T0 має 34 файли: 20 API, 8 repository, 3 concurrency, 3 unit. Модульні fixtures `profile_app`, `application_app`, `review_app` використовують синтетичні ізольовані файли через `tmp_path`, `AppConfig` і TestClient. Тести без БД та сценарії з кількома тимчасовими файлами теж наявні. Існують докази rollback, stale transitions, атомарності PATCH та LWW. Точний позитивний round-trip прямого апострофа в назві Internship не знайдено. `audit/core-coverage-index.csv` індексує докази, а не виміряне покриття коду.

`internship-slice` v1 збігається з тегом `lab02-skill-v1` на `4fd42d5054321bf78ad4a139c9b3d6457a3c3706`. Skill вимагає одного підзрізу, явних AC і allowlist, safety review, ізольованих fixtures, фіксації фактичних результатів та максимум двох автоматичних виправних ітерацій. Довідник охоплює G2, SIM-S01–06 та M01–M14; напис «v0 draft» у його заголовку історичний. Для майбутнього виправлення M1 погоджено M05 / SIM-S03 і ручне застосування. [Skill](../.agents/skills/internship-slice/SKILL.md) · [Карта зрізів](../.agents/skills/internship-slice/references/slices.md)

Початкове середовище за прийнятим аудитом: Python 3.14.5, SQLite 3.50.4, pytest 9.2.0, Ruff 0.17.6. Pytest і Ruff є в декларації та lock. Для pytest-cov, coverage і Bandit декларацій, lock-записів та метаданих у перевіреній `.venv` не знайдено. Підготовка чистого середовища й нові вимірювання залишаються відкритими. [Конфігурація](../pyproject.toml) · [Lock](../requirements-lock.txt)

**Історія ЛР2.** Незалежний прогін — 328 passed, 1 warning на прийнятому документаційному SHA зі збереженим програмним деревом. Трасування — 154 PASS, 53 PARTIAL, 163 NOT RUN. Початкових вимірювань ЛР3 ще немає. Відкриті питання ЛР2: формальне погодження викладачем, TR-0216, TR-0236, TR-0042, UI та розширені операційні перевірки. [Звіт ЛР2](lab-02.md) · [Трасування](traceability.csv)
