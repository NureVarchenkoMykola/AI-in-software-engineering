# LR3-INT-05 · Початкові вимірювання R0/T0

## Мета, база й середовище

Мета — зафіксувати відтворювану початкову точку для майбутнього порівняння T0 і T1. Виміряний **R0** — `26bb87039ccc0529627d6f0fb502fd52b35c148c` (`lab02-implemented`). Перевірено збіг дерева app/ `593c7eb31d8de32b0cc14677112a3d8814f166cb` і дерева T0 `c7d728937eb8cb06abe3ffb03a7c692b6775c654` із тегом. Документаційний HEAD на `lab03/integration` — `8e2a7ed41b90e125d94e29fc1d31e0e5c1db5d37`. Skill v1 — `4fd42d5054321bf78ad4a139c9b3d6457a3c3706`. SHA-256 lock — `c5b31b1f597d3e294294a8c659fcffd523e06709b81a2ee8217b4e199ec0064d`.

Через явний `.\.venv-lr3\Scripts\python.exe` повторно звірено версії: Python 3.14.5, SQLite 3.50.4, pip 26.1.1, pytest 9.2.0, pytest-cov 7.1.0, coverage 7.18.0, Bandit 1.9.4, Ruff 0.17.6. Попередня прийнята звірка середовища зафіксувала 39 залежностей (31 + 8). [Середовище](lr3-environment.md) · [Методика](lr3-experiment-plan.md)

## Команди відтворення

Нижче команди для майбутнього відтворення. Під час LR3-INT-05 аналізувалися надані артефакти без повторних прогонів.

```powershell
$python = '.\.venv-lr3\Scripts\python.exe'
& $python -m pytest --collect-only -q
& $python -m pytest -q
& $python -m pytest -q --cov=app --cov-branch --cov-report=term-missing --cov-report=json:reports/lr3/coverage-t0.json
& $python -m bandit -r app -f json -o reports/lr3/bandit-r0.json
```

Для повторів використати окремий каталог доказів. Зовнішній stopwatch охоплює повний виклик команди. Зберігати його значення, власну тривалість pytest і exit code окремо. Для T1 використати однакові команди, спосіб вимірювання, хост, версії й область app/.

## Історія прогонів і наявність доказів

| Прогін | Результат | Pytest, с | Stopwatch, с | Exit | Джерело |
|---|---|---:|---:|---:|---|
| Початкова спроба | INVALID RUN, стандартного підсумку немає, причина невстановлена | — | 22.1510931 | -1 | [Лог](../reports/lr3/pytest-t0-attempt-01-invalid.log) |
| Діагностика Health, faulthandler, `-vv -s` | 9 passed, 1 warning | 14.63 | — | 0 | [Ретроспективне зведення](../reports/lr3/pytest-t0-diagnostic-summary.txt) |
| Повна діагностика, faulthandler, `-vv -x` | 328 passed, 1 warning | 425.77 | 442.0416754 | 0 | [Ретроспективне зведення](../reports/lr3/pytest-t0-diagnostic-summary.txt) |
| Collection | 328 зібрано | 1.66 | — | — | [Лог](../reports/lr3/pytest-t0-collect.log) |
| Стандартний T0 | 328 passed, 1 warning, 0 failed/skipped/errors за підсумком | 341.03 | 357.0392496 | 0 | [Лог](../reports/lr3/pytest-t0.log) |
| Coverage T0 | 328 passed, 1 warning | 179.05 | 187.1977586 | 0 | [Лог](../reports/lr3/coverage-t0.log) |

Комплект доказів — 9/9. Студент створив [діагностичне зведення](../reports/lr3/pytest-t0-diagnostic-summary.txt) ретроспективно з раніше повідомленого термінального виводу. Файл прямо вказує джерело та тип артефакту. Результати збігаються з повідомленими раніше; первинного необробленого логу та незалежного доказу запуску цей файл не надає. Зі слів студента, аномалія не відтворилася. INVALID RUN не встановлює дефект застосунку. [Метадані](../reports/lr3/baseline-metadata.txt)

## Метрики T0/T1

| Метрика на R0 | T0 | T1 |
|---|---:|---|
| Collected / passed | 328 / 328 | NOT MEASURED |
| Warnings | 1 | NOT MEASURED |
| Стандартний pytest / stopwatch, с | 341.03 / 357.0392496 | NOT MEASURED |
| Line coverage | 1941/2042 = 95.05386875612145% | NOT MEASURED |
| Branch coverage | 392/482 = 81.32780082987551% | NOT MEASURED |
| Combined coverage | 92.43264659270999% | NOT MEASURED |
| Mutation score | NOT MEASURED | NOT MEASURED |

Python json прочитав [coverage JSON](../reports/lr3/coverage-t0.json), метадані `branch_coverage=true`. 101 missing lines, 0 excluded lines, 90 missing branches, 86 partial branches. Partial і missing є окремими лічильниками. Повідомлена помилка Windows PowerShell ConvertFrom-Json не свідчить про пошкодження файла. Серед модулів із найнижчим line coverage — `app/services/applications.py` 87.20%, `app/config.py` 87.50%, `app/data/db.py` 89.66%. Найнижчі branch-частки серед модулів із гілками — `app/config.py`, `app/data/db.py`, `app/security.py` по 50%; далі `app/services/applications.py` 70.73%. Coverage не замінює доказову звірку нормативних AC.

## Bandit і початковий реєстр

JSON і лог узгоджені: 3240 LOC, 3 findings, severity H/M/L = 0/2/1, confidence H/M/L = 1/2/0, skipped_tests = 0, nosec = 0, errors = [], exit 1 через findings. PowerShell NativeCommandError обгорнув інформаційний stderr; Bandit записав валідний JSON, scan errors відсутні. [Лог](../reports/lr3/bandit-r0.log) · [JSON](../reports/lr3/bandit-r0.json)

Джерело всіх записів — Bandit, версія коду — R0 `26bb87039ccc0529627d6f0fb502fd52b35c148c`. Поточний метод — звірка полів JSON. Рішення щодо реального дефекту для всіх — відкласти до незалежного аналізу.

| ID | Твердження сканера й доказ | Статус дефекту | Питання майбутньої перевірки |
|---|---|---|---|
| BND-01 | B608, app/data/applications.py:54, MEDIUM/MEDIUM, CWE-89 | NOT VERIFIED | Походження _CANDIDATE_FIELDS, вплив даних користувача, bind internship_id та reference, де застосовні. |
| BND-02 | B608, app/data/applications.py:65, MEDIUM/MEDIUM, CWE-89 | NOT VERIFIED | Ті самі питання для другого запиту. |
| BND-03 | B101, app/services/auth.py:151, LOW/HIGH, CWE-703 | NOT VERIFIED | Походження company_name, попередня валідація, чи є assert єдиним захистом, поведінка при оптимізованому виконанні. |

## Гігієна та рішення

Перевірено вісім наявних артефактів. У межах перегляду й пошуку сигнатур реальних секретів або персональних заявок не виявлено. Bearer-подібне значення й reference в collection є синтетичними параметрами тестів. Файлів БД, середовища, дублікатів за SHA-256 і нерелевантних тимчасових файлів не виявлено. Логи декодуються як UTF-16 із CRLF, метадані — UTF-8 з BOM/CRLF, Bandit JSON — UTF-8/CRLF, coverage JSON — UTF-8/LF. Локальні абсолютні шляхи присутні в metadata та кількох pytest-логах. Перед публікацією потрібен огляд шляхів і формату; будь-які очищені копії слід погодити окремо. Оригінали збережено.

StarletteDeprecationWarning стосується httpx у TestClient. Coverage-прогін завершився швидше за стандартний і діагностичний. Причина невідома, ці числа не оцінюють продуктивність застосунку.

LR3-INT-05-R1 підтвердив наявність дев’ятого файла. Зведення — UTF-8/LF, SHA-256 `225dbecd0895937ea676b88f8f78fe6adc6ca2b5a2350b8399eaaade51cc7ce4`. Coverage JSON складається з одного рядка без кінцевого переносу. Перед публікацією UTF-16 логи потребують перевірки читабельності в Git, а CRLF-файли — перевірки staged whitespace та збереження байтів. Оригінали збережено.

LR3-INT-05-R2 додав [маніфест SHA-256](../reports/lr3/baseline-sha256.txt) із дев’ятьма оригінальними артефактами та [локальну політику Git](../reports/lr3/.gitattributes). Для .log, .txt і .json у reports/lr3 атрибут `-text` зберігає EOL, а `whitespace=cr-at-eol` дозволяє CR наприкінці рядка. На Git 2.51.0.windows.2 для всіх дев’яти файлів перевірено відсутність filter і working-tree-encoding та рівність Git blob-хешів із фільтрами й без них. SHA-256 до і після збіглися. Локальні абсолютні шляхи в оригіналах залишилися. Погодження їх публікації не зафіксовано.

R0 зафіксовано як поточний виміряний програмний baseline. Якщо коректний тест T1 згодом виявить реальний дефект, застосувати процедуру перегляду R0 з плану й повторити початкові вимірювання з оригінальним T0. Повторне технічне рев’ю LR3-INT-05-R1 — ACCEPTED. **G3 CLOSED — ACCEPTED**, G4–G10 OPEN. Формальне погодження викладачем не підтверджено.
