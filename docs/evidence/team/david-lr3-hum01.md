# HUM-01 · Allowed actions протягом життєвого циклу Internship

## Учасник і базова версія

Тавдгірідзе Давид, lab03/david-tests. Спільний base commit 7e5031eb276454a5a95c26212c1925846ba9ac9b. R0 26bb87039ccc0529627d6f0fb502fd52b35c148c. T0+AI tree 619db86d7cdc59057fba674cd742f21b7249ad9d.

## Мета, джерела та прогалина

Мета — перевірити точні owner allowed_actions одного ID в усіх п’яти статусах, включно зі змінами після заповнення Draft і виправлення Rejected. Основна прив’язка FR-18 / AC-07.10 / TR-0053 / API-16. Додаткові прив’язки: FR-16 / AC-07.1–2 / TR-0044–0045 (API-15/17), FR-16/17 / AC-07.7 / TR-0050 (API-15/17/18), FR-17 / AC-07.3/8 / TR-0046/0051 (API-17/18), FR-19 / AC-07.4/5/12 / TR-0047/0048/0055 (API-20/21), FR-20 / AC-07.6/9 / TR-0049/0052 (закриття API-18). Переходи I01–I05. [Вимоги](../../requirements.md) · [API](../../api-contract.md) · [Traceability](../../traceability.csv) · [Аналіз прогалин](../../lr3-test-gap-analysis.md)

test_send_queue_rejection_and_resubmission охоплює частину переходів, ревізії та історію. test_close_preserves_existing_applications_and_history охоплює закриття й збереження заявок. Management-тести перевіряють окремі проєкції. HUM-01 додає вісім перевірок точного набору дій для одного ID через owner GET, включно з двома циклами Pending Review та розмежуванням проєкцій. [Moderation](../../../tests/api/test_moderation.py) · [Management](../../../tests/api/test_internships.py)

## Людське підтвердження та AI feedback

За наданими відомостями Давид підтвердив постановку та oracle з вісьмома точками і надав відповіді для людського рев’ю. Він пояснив доступність applications після Closed, відмінність доступу Moderator та owner і можливість помилки у списку дій за правильного статусу.

Перші два пояснення було переплутано. Нижче саме **AI feedback**. Відправлення Draft залежить від повноти й валідності обов’язкових полів. Повторне відправлення Rejected додатково потребує фактичного збереженого виправлення відносно snapshot відхилення. AI допоміг із нормативним аналізом та реалізацією. Остаточне рев’ю коду Давидом ще попереду.

## Вісім контрольних точок

| Точка | Дія | Owner status | Точний набір |
|---|---|---|---|
| 1 | API-15 з порожнім payload | Draft | edit, applications |
| 2 | API-17 заповнює обов’язкові поля | Draft | edit, send_for_review, applications |
| 3 | API-18 send із Draft | Pending Review | applications |
| 4 | API-21 reject із ревізією з API-20 | Rejected | edit, applications |
| 5 | API-17 змінює places із 2 на 3 | Rejected | edit, send_for_review, applications |
| 6 | API-18 send із Rejected | Pending Review | applications |
| 7 | API-21 approve із новою ревізією з API-20 | Published | close, applications |
| 8 | API-18 close із Published | Closed | applications |

## Assertions і реалізація

Кожний API-16 GET перевіряє HTTP 200, статус, незмінний ID, масив рядків, унікальність і точний набір без вимоги до порядку. Очікування задані вручну з API-контракту й guards I01–I05. Для Moderator API-20 підтверджує ID і ревізію першого циклу без allowed_actions, а API-16 повертає 403 ROLE_FORBIDDEN. Повторне схвалення використовує ревізію другого циклу. Існуючий review_app забезпечує окрему SQLite-БД у tmp_path та узгоджені керовані джерела часу.

Node ID: `tests/api/test_moderation.py::test_allowed_actions_follow_internship_lifecycle`. Git diff містить лише одну додану непараметризовану функцію. Побайтний префікс збігся з base, статичний AST підтвердив незмінність усіх 35 успадкованих top-level вузлів. Імпорти, спільні helpers, fixtures і наявні assertions збережено.

## Межі та статус

Перевіряється проєкція owner і розмежування з Moderator у вказаному сценарії. UI, всі варіанти помилок, повна історія модерації, stale-review та обробка заявок після закриття поза цим доказом. Статуси traceability збережено.

Стан на момент реалізації — **NOT RUN**. Очікуваний набір 331 + 1 = 332, фактичний збір ще не проводився. Взаємне пояснення HUM-03 — **PENDING** до публікації внеску Олександра та особистого пояснення Давидом. G5 OPEN.

## LR3-HUM-01-R2 · Виконання 10.12.2026

Давид створив персональну гілку, підтвердив постановку та надав відповіді для рев’ю. Він особисто виконав в PowerShell цільовий збір і запуск, повний збір і регресію, зафіксував exit codes, виміряв зовнішній час та звірив SHA-256 тесту перед запуском і після обох виконань. Роль AI та уточнення оракула наведені вище. Остаточне особисте приймання реалізованого коду окремо не підтверджено.

Цільовий лог підтверджує Windows, Python 3.14.5, pytest 9.2.0, pytest-cov 7.1.0 і явний інтерпретатор .venv-lr3. Запрошення оболонки показувало .venv, але команда використовувала абсолютний шлях до .venv-lr3. Lock-файли збігаються з базою. Нижче команди для того самого інтерпретатора з кореня репозиторію.

```powershell
$lr3Python = (Resolve-Path '.venv-lr3/Scripts/python.exe').Path
$hum01 = 'tests/api/test_moderation.py::test_allowed_actions_follow_internship_lifecycle'
& $lr3Python -m pytest --collect-only -q $hum01
& $lr3Python -m pytest -vv $hum01
& $lr3Python -m pytest --collect-only -q
& $lr3Python -m pytest -q
```

| Перевірка | Результат | Pytest, с | Stopwatch, с | Exit |
|---|---|---:|---:|---:|
| Цільовий збір | 1 collected | 1.85 | — | 0 |
| Цільовий запуск | 1 passed | 2.26 | 3.1822473 | 0 |
| Повний збір | 332 collected | 1.17 | — | 0 |
| Повна регресія | 332 passed | 157.37 | 164.1125849 | 0 |

В обох виконаннях 0 failed, errors і skipped. Кожний лог містить одне відоме StarletteDeprecationWarning щодо httpx у TestClient. Коди виходу та зовнішній таймер зафіксовано зі студентського термінального виводу. Codex звірив логи без повторного запуску. [Маніфест](../../../reports/lr3/team/david/hum01-sha256.txt)

Збережено всі 331 унікальні node IDs T0+AI в тому самому відносному порядку. Єдина різниця — додавання HUM-01. Базовий T0+AI мав 331 passed, 1 warning, 154.35 с за pytest та 162.6366181 с за stopwatch, exit 0. Приріст становить один випадок. Одиничні прогони не встановлюють причин зміни часу. Coverage і mutation score — NOT MEASURED, остаточний T1 ще не сформовано. [T0+AI](../../lr3-ai-test-results.md)

Успішний pytest case підтвердив усі вісім контрольних точок вище, розмежування Moderator і owner, 403 ROLE_FORBIDDEN і ревізії. Початковий Draft має revision 0. I01 та I02 додають рівно 1, Reject і PATCH ревізії не змінюють. Отже, перше очікування 1, друге — перша ревізія + 1. API-20 повертає ревізію актуального Pending Review для API-21. [Вимоги §6.1.6, I01/I02 та D-61](../../requirements.md) · [API](../../api-contract.md)

Основний доказ стосується FR-18 / AC-07.10 / TR-0053 / API-16. Всі рольові й бізнес-варіанти, загальна атомарність, усі stale revisions та збереження конкретних Application після Closed поза межами HUM-01. Перед G6 окремо розглянути всі 22 PARTIAL AC-поверхні.

SHA-256 test_moderation.py — af51b6ad71a08f7e2ee38a8ebcbf5d40ca543cdb93e45e2d6ad5b43c0bd4a12c. Git diff підтвердив 61 доданий рядок і 0 видалених. Повторний AST-розбір підтвердив 35 збережених вузлів і один новий. Інші тести й app/ збігаються з базою.

| Оригінальний лог | Байти | CRLF | SHA-256 |
|---|---:|---:|---|
| hum01-collect.log | 1218 | 9 | bf6f87169f212401676603ef3d2ee24917a98a37889836bb15f6d55fdcfb600b |
| hum01-targeted.log | 2170 | 17 | 9f22ecef97da14387342fbff9e200195c6812092212069340c8a69457615163d |
| hum01-full-collect.log | 62158 | 340 | 7fe88469a73b95d07e74156e80e0afe02b140cf9ff1ab848e7d9d927bb82714b |
| hum01-regression.log | 1898 | 12 | 1d3c6a3fbfbad83a5ca4eb9c7d868dcd8bb6f53510468996f4044adce9228b37 |

Усі логи UTF-16LE з BOM, CRLF та локальними абсолютними шляхами. Git attributes: text unset, whitespace cr-at-eol, filter та working-tree-encoding unspecified. Хеші з фільтрами та без них збігаються. Перед публікацією врахувати локальні шляхи й обмеження текстового перегляду UTF-16. Оригінали збережено.

**Виконання PASS. Git-публікація PENDING. Взаємне пояснення HUM-03 PENDING. G5 OPEN.**
