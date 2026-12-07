# M14 — незалежна перевірка Backup/Restore та PT-12

Лабораторна робота №2 з дисципліни «Штучний інтелект у програмній інженерії».

- Проєкт: Student Internship Manager.
- Учасник: Максименко Марко (QA Engineer / Python Software Engineer).
- Дата виконання: 06.12.2026.
- Репозиторій: https://github.com/NureVarchenkoMykola/AI-in-software-engineering
- Базова гілка: `lab02-preparation`.
- Робоча гілка: `lab02/final-marko-restore`.
- Фактичний HEAD до змін: `8f671ab6ba4d2f9bc63572cbdf3263670db1d2e5` (збігається із заданим baseline).
- Початкове робоче дерево: чисте (`git status --short` без виводу).
- Загальний статус індивідуальної перевірки: **PASS у виконаних межах**. Повний нормативний PT-12 та операційний BACKUP-01 — **PARTIAL**. G10 не закрито; фінальне незалежне приймання не заявляється.

Статуси: PASS — виконано, критерій пройдено; FAIL — виконано, критерій не пройдено; PARTIAL — підтверджено лише частину; NOT RUN — перевірка не виконана або немає окремого доказу її виконання. Джерело фактичних результатів — консольний вивід та скриншоти, надані Марком під час локального виконання. Наведені команди є скороченим відтворюваним описом; секрети та абсолютні персональні шляхи вилучено. AI не запускав команди на комп'ютері учасника.

## 1. Нормативна база та межі змін

Read-only аналіз на фіксованому SHA через GitHub: `.agents/skills/internship-slice/SKILL.md` (v1), `references/slices.md` у каталозі Skill, `docs/requirements.md`, `docs/architecture.md`, `docs/api-contract.md`, `docs/traceability.csv`, `docs/evidence/m14/manual-demo-results.md`, `docs/evidence/m14/final-verification.md`, `docs/evidence/m14/manual-demo-plan.md`, `tests/repository/test_backup_restore.py`. Додатково розглянуто `app/cli.py`, `app/api/auth.py`, `app/services/auth.py`, `requirements-lock.txt`, `tests/api/test_application_save.py`, `tests/api/test_applications.py`, `tests/api/test_internships.py`, `tests/api/test_moderation.py`, `tests/unit/test_cli_maintenance.py`.

Трасування: NFR-05, BACKUP-01 (TR-0297), RESTORE-01 (TR-0298), ISO-01, FK-01, API-12, API-17, PT-12 (TR-0261), FR-12, FR-20, FR-27, AC-05.5/05.6, LR1-D-14/45/51/57/83. API-12 — Save Existing Draft без тіла та query; повторний виклик не створює записів і не змінює час чи історію. API-17 — нормалізований ідентичний PATCH у Rejected не є виправленням.

У командному evidence Давида попередній ручний Restore завершився помилкою автентифікації до копіювання SQLite, тоді як автоматизовані тести та контрольний CLI Restore пройшли. Це не є підтвердженим дефектом реалізації. Завдання Марка — незалежне відтворення на новій синтетичній БД.

План та точний allowlist надано до редагування; Марко явно погодив allowlist перед додаванням тесту:

- `tests/api/test_moderation.py` — один новий regression test;
- `docs/evidence/team/marko-restore-verification.md` — цей індивідуальний доказ.

Production-код, SRS, API contract, lock-файл, Skill та спільні `docs/ai-log.md`, `docs/traceability.csv`, `docs/lab-02.md` не змінювалися. Формальне погодження масштабу викладачем у попередньому командному evidence залишається OPEN. Skill використано як прочитану інструкцію (ручний fallback); автоматична активація та повторна перевірка всіх процесних gates на хості Марка не підтверджені. Погодження allowlist не замінює цих gates.

## 2. Середовище та підготовка

| Перевірка | Фактичний результат | Статус |
| --- | --- | --- |
| ОС / shell | Windows, PowerShell, VS Code | PASS |
| Python | 3.14.10 | PASS |
| SQLite | 3.50.4 | PASS |
| pytest | 9.2.0 | PASS |
| Ruff | 0.17.6 | PASS |
| Залежності | встановлення з незмінного `requirements-lock.txt`; `pip check`: No broken requirements found. | PASS |
| Звірка кожної з 31 lock-версії окремо | окремий вивід не надано | NOT RUN |
| Гілка / HEAD | відповідають зазначеним вище | PASS |
| Початкове дерево | чисте | PASS |
| Ізоляція | новий каталог `sim-marko-*` у системному Temp, venv і SQLite поза Git | PASS |

Команди підготовки, виконані людиною:

```powershell
git clone -b lab02-preparation https://github.com/NureVarchenkoMykola/AI-in-software-engineering.git
git switch -c lab02/final-marko-restore
git branch --show-current
git rev-parse HEAD
git status --short
py -3.14 -m venv "$demo\venv"
$python = "$demo\venv\Scripts\python.exe"
& $python -m pip install -r requirements-lock.txt
& $python -m pip check
& $python --version
& $python -c "import sqlite3; print(sqlite3.sqlite_version)"
& $python -m pytest --version
& $python -m ruff --version
```

`$demo` — окремий тимчасовий каталог, `$source` — `source.sqlite` у ньому. Не використано БД Давида або робочу БД іншого учасника. Перед першим bootstrap `Test-Path $env:SIM_DB_PATH` повернув False. Окремі числові exit codes команд підготовки не збережено; наведено фактичний вивід перевірок.

## 3. Ручна підготовка синтетичних даних

```powershell
$env:SIM_DB_PATH = $source
& $python -m app.cli bootstrap-admin --maintenance
& $python -m app.cli create-staff --role Moderator
& $python -m uvicorn app.main:create_app --factory --host 127.0.0.1 --port 8014
```

CLI credentials вводилися інтерактивно, штатну автентифікацію не обходили. Початкові спроби bootstrap завершувалися `Maintenance command failed.`; проби `getpass` показували неочікувану довжину тестового введення. Read-only перевірка `user_account` до успішного bootstrap повертала `[]`. Після повторного коректного введення отримано `Maintenance command completed.`. Точну причину первинних відмов не встановлено. Успішний `create-staff` завершився exit 0; у БД було по одному System Administrator і Moderator. Окремий числовий exit code успішного bootstrap у наведеному текстовому журналі не зафіксовано, успішне створення підтверджено станом БД та подальшою CLI-автентифікацією.

API запущено на localhost, порт 8014. Використано PowerShell `Invoke-WebRequest` / `Invoke-RestMethod`; JSON-запити надсилалися з `application/json; charset=utf-8`, Bearer-токени зберігалися лише в змінних. У звіт їх не включено.

| Операція | Фактичний результат | Статус |
| --- | --- | --- |
| Bootstrap Administrator | CLI завершився успішно; один адміністратор | PASS |
| Create Moderator | CLI exit 0; один модератор | PASS |
| Uvicorn / Swagger / OpenAPI | запуск успішний; Swagger/OpenAPI HTTP 200 | PASS |
| Окремий Health HTTP status | окремого підтвердженого виводу немає | NOT RUN |
| POST `/api/v1/auth/signup` (Student) | HTTP 201 після первинної відмови 422 VALIDATION_ERROR | PASS |
| POST `/api/v1/auth/signup` (Company Representative) | HTTP 201 | PASS |
| POST `/api/v1/auth/login` (Moderator) | HTTP 200 після первинної відмови 401 | PASS |
| POST `/api/v1/companies/me/internships` | створено Internship ID 1; окремий HTTP status створення не збережено | PASS (стан) |
| POST `/api/v1/companies/me/internships/1/commands` (send_for_review) | повторна команда: STALE_STATE; read-back: Pending Review | PASS (стан); первинний HTTP status не збережено |
| GET `/api/v1/moderation/internships` / detail | Pending Review, review_revision=1 | PASS |
| POST `/api/v1/moderation/internships/1/commands` (approve) | HTTP 200, Published | PASS |
| GET `/api/v1/internships?q=Marko&work_format=Remote` | практика знайдена, Published, deadline_expired=False | PASS |
| POST `/api/v1/internships/1/applications` (Draft) | HTTP 201 | PASS |

Причини первинних 422/401 не встановлено; після повторного введення запити успішні. Для повторного send_for_review отримано передбачений контрактом конфлікт STALE_STATE; повторний запис не потрібен, оскільки read-back підтвердив Pending Review. Відповідь не є доказом дефекту. Не всі успішні GET мали окремо надрукований HTTP status, тому його не вигадано.

Контрольна практика: Internship ID 1, Company ID 1, `Marko Backend Internship`, `Marko Demo Company`, статус Published, дедлайн 2027-01-05. Усі дані синтетичні.

## 4. PT-12 — ручний Save Existing Draft

Контроль до Save: Application ID 1, Student ID 3, Internship ID 1, reference `APP-000001`, status Draft, `submitted_at=null`, `created_at=updated_at=2026-12-06T19:02:44.534910Z`. Історія — одна подія ID 1, previous_status=null, new_status=Draft, initiator_role=Student, changed_at=2026-12-06T19:02:44.534910Z.

Виконано:

```powershell
$owner = '/api/v1/students/me/applications/APP-000001'
$beforeDraft = Invoke-RestMethod "$base$owner" -Headers $s
$beforeDb = Get-DraftSnapshot
$save1 = Invoke-WebRequest -UseBasicParsing -Method Post -Uri "$base$owner/save-draft" -Headers $s -ErrorAction Stop
Start-Sleep -Seconds 2
$save2 = Invoke-WebRequest -UseBasicParsing -Method Post -Uri "$base$owner/save-draft" -Headers $s -ErrorAction Stop
$afterDb = Get-DraftSnapshot
$beforeDb -ceq $afterDb
$save1.Content -ceq $save2.Content
$afterDraft = Invoke-RestMethod "$base$owner" -Headers $s
($beforeDraft | ConvertTo-Json -Depth 10 -Compress) -ceq ($afterDraft | ConvertTo-Json -Depth 10 -Compress)
```

`Get-DraftSnapshot` використовував SQLite read-only URI `mode=ro`, `SELECT * FROM application ORDER BY id` та `SELECT * FROM application_status_history ORDER BY id`, із серіалізацією JSON.

| Критерій | Фактичний результат | Статус |
| --- | --- | --- |
| Save №1 / №2 | HTTP 200 / 200 | PASS |
| ID / reference / Draft / submitted_at | 1 / APP-000001 / Draft / null; незмінні | PASS |
| created_at / updated_at | незмінні | PASS |
| Кількість заявок / історій | 1 / 1; незмінні | PASS |
| Повний snapshot двох таблиць | True | PASS |
| Відповіді двох Save | True | PASS |
| Деталі заявки до/після | True | PASS |

Ручний сценарій API-12 — PASS. Повний TR-0261 не прирівнюється до одного сценарію; додаткове автоматизоване покриття API-17 наведено в §8.

## 5. Контрольні дані та перший CLI Backup

API зупинено для контрольної процедури. `Get-ControlSnapshot` читав через SQLite `mode=ro` повні бізнес-рядки семи таблиць і проєкцію `id,email,role` таблиці `user_account`, без паролів, хешів і токенів. Сесії не включено до цього snapshot, оскільки їх очікувано відкликає Restore. Порівняння JSON у цьому сценарії пройшло; для семи таблиць SELECT без явного ORDER BY, тому це доказ конкретного контрольного набору, а не загальна гарантія порядку рядків.

| Таблиця | Кількість до Backup |
| --- | ---: |
| user_account | 4 |
| student_profile | 1 |
| company | 1 |
| internship | 1 |
| internship_status_history | 3 |
| application | 1 |
| application_status_history | 1 |
| accepted_notification | 0 |

```powershell
$beforeBackup = Get-ControlSnapshot $source
$copies = Join-Path $demo 'backups'
New-Item -ItemType Directory -Path $copies
& $python -m app.cli backup --directory $copies
$LASTEXITCODE
$backup = Get-ChildItem -LiteralPath $copies -Filter 'sim-backup-*.sqlite' | Sort-Object Name -Descending | Select-Object -First 1
Test-DatabaseIntegrity $backup.FullName
$backupSnapshot = Get-ControlSnapshot $backup.FullName
$beforeBackup -ceq $backupSnapshot
```

`Test-DatabaseIntegrity` відкривав файл через read-only URI, виконував `PRAGMA foreign_keys=ON`, `PRAGMA integrity_check`, `PRAGMA foreign_key_check`.

| Перевірка | Фактичний результат | Статус |
| --- | --- | --- |
| CLI Backup | Maintenance command completed.; exit 0 | PASS |
| Backup file | 118784 байти; UTC timestamp у назві 20261206T190605Z | PASS |
| integrity_check | `[('ok',)]` | PASS |
| foreign_key_check | `[]` | PASS |
| Контрольний snapshot | True | PASS |

Ротація семи копій за вісім запусків, планувальник та аудит ACL не виконувалися; повний BACKUP-01 — PARTIAL.

## 6. Перший ізольований CLI Restore

```powershell
$env:SIM_DB_PATH = $source
$restored = Join-Path $demo 'restored.sqlite'
Test-Path $restored
$sourceHashBefore = (Get-FileHash $source -Algorithm SHA256).Hash
$backupHashBefore = (Get-FileHash $backup.FullName -Algorithm SHA256).Hash
& $python -m app.cli restore-test --backup $backup.FullName --destination $restored --maintenance
$LASTEXITCODE
Test-Path $restored
Test-DatabaseIntegrity $restored
$restoredSnapshot = Get-ControlSnapshot $restored
$beforeBackup -ceq $restoredSnapshot
$sourceHashBefore -ceq (Get-FileHash $source -Algorithm SHA256).Hash
$backupHashBefore -ceq (Get-FileHash $backup.FullName -Algorithm SHA256).Hash
```

| Перевірка | Фактичний результат | Статус |
| --- | --- | --- |
| Ціль до Restore | Test-Path False | PASS |
| Штатна автентифікація адміністратора | CLI завершився успішно | PASS |
| CLI restore-test | Maintenance command completed.; exit 0 | PASS |
| Ціль після Restore | Test-Path True | PASS |
| integrity_check | `[('ok',)]` | PASS |
| foreign_key_check | `[]` | PASS |
| Бізнес-дані до Backup / після Restore | True | PASS |
| SHA-256 джерела до/після Restore | рівні (True) | PASS |
| SHA-256 Backup до/після Restore | рівні (True) | PASS |

Значення контрольних сум у звіт не включено. Оригінал та Backup не перезаписано. API запущено з `SIM_DB_PATH`, що вказує на `restored.sqlite`. При випадковому закритті термінала втрачено змінні PowerShell, зокрема початковий Bearer; усі три SQLite-файли та venv залишилися доступними (`Test-Path=True`). Перевірка HTTP 401 саме для токена першого циклу — NOT RUN. Після відновлення змінних і перезапуску API новий Login студента дав HTTP 200, GET власної заявки — HTTP 200, reference/status/history відповідають контрольним даним.

## 7. Додатковий цикл — доказ відкликання сесії

Щоб не підміняти відсутній доказ HTTP 401, виконано окремий цикл на першій відновленій синтетичній БД. Нову сесію перед повторним Backup перевірено авторизованим GET (HTTP 200). API зупинено, сесію в `$s` збережено в окремому клієнтському терміналі.

```powershell
$env:SIM_DB_PATH = $restored
$copies2 = Join-Path $demo 'session-backups'
New-Item -ItemType Directory -Path $copies2
& $python -m app.cli backup --directory $copies2
$LASTEXITCODE
$backup2 = Get-ChildItem -LiteralPath $copies2 -Filter 'sim-backup-*.sqlite' | Sort-Object Name -Descending | Select-Object -First 1
$restored2 = Join-Path $demo 'restored-session.sqlite'
Test-Path $restored2
& $python -m app.cli restore-test --backup $backup2.FullName --destination $restored2 --maintenance
$LASTEXITCODE
Test-Path $restored2
```

Для другого циклу API запускали в окремому терміналі з `SIM_DB_PATH` на `restored-session.sqlite`, порт 8014. Запити клієнта: GET `$base$owner` зі старим `$s` (HTTP status отримано через обробку WebException); POST `/api/v1/auth/login` із синтетичними credentials; GET `$base$owner` із новим `$newS`.

| Критерій | Фактичний результат | Статус |
| --- | --- | --- |
| Валідність сесії до повторного Backup | HTTP 200 | PASS |
| Другий CLI Backup | exit 0 | PASS |
| Нова ціль до/після Restore | False / True | PASS |
| Другий CLI Restore | exit 0 | PASS |
| Старий Bearer після Restore | HTTP 401 | PASS |
| Новий Login | HTTP 200 | PASS |
| GET із новим Bearer | HTTP 200 | PASS |
| Відновлена заявка | APP-000001, Draft, Internship ID 1, submitted_at=null, одна подія історії з початковим часом | PASS |

Окремий вивід session counts, integrity/FK та контрольних сум для другого циклу не надано (NOT RUN як окремі докази); для першого циклу integrity/FK і незмінність файлів підтверджено. Відкликання сесії підтверджено поведінкою API в другому циклі, а не лише перевіркою відсутності токена. Першу відновлену БД використано як джерело другого циклу; перший новий Login закономірно додав у неї сесію. Production DB не замінювали. Дефект Restore не відтворено; причина відмови на хості Давида залишається невідомою.

## 8. Regression test — відсутня частина PT-12

Наявний `tests/api/test_application_save.py::test_save_draft_is_a_repeatable_no_op` уже перевіряє повторне збереження Draft у трьох комбінаціях доступності практики/дедлайну, включно з усіма полями Application та історією. Дублювати його не потрібно. TR-0261 у baseline позначено PARTIAL, зокрема бракувало нормалізованого no-op для Rejected Internship.

Додано один тест:

`tests/api/test_moderation.py::test_rejected_internship_normalized_patch_is_no_op`

Тест створює практику, відправляє на модерацію та відхиляє через наявні helpers, зберігає повний рядок і проєкцію історії, двічі виконує нормалізовано ідентичний PATCH (trim title та trim/dedup technology_stack) зі зміною контрольного часу. Перевіряє HTTP 200, рівність representation і persisted snapshot, незмінність ID, timestamps, review_revision, last_rejected_snapshot та history. Повторний Send без фактичних виправлень повертає HTTP 409 `NO_CORRECTIONS` без мутацій. Перевірки пройшли в pytest.

Safety review до pytest: переглянуто повний diff; 1 файл, 56 доданих рядків, 0 видалених; нових imports, залежностей, мережевих операцій, subprocess або production writes не додано. Використано наявну `review_app` з `tmp_path` та локальним TestClient. Наявні тести не послаблено. Нових тестових облікових даних у diff немає. Виправних спроб після pytest — 0.

PT-12: ручний API-12 — PASS; новий API-17 regression — PASS. Загальний TR-0261 — PARTIAL, оскільки окремий явний combined cross-workflow boundary не був предметом цього патча; спільну матрицю трасування не редагували. Повторний ручний Save після Restore окремо не запускався; на відновленій БД перевірено GET та Login.

## 9. Автоматизовані перевірки

Усі команди виконані Марком локально після review diff. Інтерпретатор — Python 3.14.10 із тимчасового venv.

```powershell
& $python -m pytest -q tests/api/test_moderation.py::test_rejected_internship_normalized_patch_is_no_op
& $python -m pytest -q tests/api/test_application_save.py tests/api/test_moderation.py tests/repository/test_backup_restore.py tests/unit/test_cli_maintenance.py tests/unit/test_cli.py
& $python -m pytest -q
& $python -m ruff check app tests --select E4,E7,E9,F,I
git diff --check
```

| Перевірка | Фактичний результат | Час | Exit code | Статус |
| --- | --- | --- | ---: | --- |
| Новий regression test | 1 passed, 1 warning | 1.34 s | 0 | PASS |
| Цільовий набір | 24 passed, 1 warning | 14.76 s | 0 | PASS |
| Повний pytest | 310 passed, 1 warning | 111.32 s | 0 | PASS |
| Ruff E4,E7,E9,F,I | All checks passed! | — | 0 | PASS |
| git diff --check (тестовий diff до створення evidence) | без виводу | — | 0 | PASS |

Warning в усіх трьох pytest-запусках: `StarletteDeprecationWarning: Using httpx with starlette.testclient is deprecated; install httpx2 instead.` Попередження надходить із FastAPI/Starlette TestClient, не є падінням тесту; залежності не змінювалися. Collection errors та failing tests не зафіксовані. Попереднє командне evidence містило 309 passed; фактичний прогін Марка — 310 passed після додавання одного тесту.

Перед створенням цього звіту `git status --short` показував лише `M tests/api/test_moderation.py`; `git diff --stat` — 1 file changed, 56 insertions(+). Фінальний Git review після додавання цього нового невідстежуваного evidence-файла потребує окремого виконання людиною (NOT RUN на момент складання звіту). Звичайний git diff не охоплює невідстежуваний файл; необхідний окремий whitespace review. Commit, push, merge не виконувалися.

## 10. Внесок Марка, AI та остаточні межі

Марко самостійно виконав локальні Git/environment операції, CLI з інтерактивною автентифікацією, API-запити, read-only SQLite перевірки, Backup/Restore у два окремі цикли, порівняння даних, вставив узгоджений regression test, надав diff та запустив pytest/Ruff. AI використано для read-only аналізу нормативних джерел і наявного покриття, планування та підготовки команд, інтерпретації фактичного виводу, формування коду одного regression test, review diff і підготовки цього звіту. AI не має незалежного прямого доступу до локального хоста; self-review не є незалежним людським прийманням. Паролі, токени, їхні хеші та SQLite-файли в цей звіт не включено.

| Підсумок | Статус |
| --- | --- |
| Незалежний ручний CLI Backup/Restore на синтетичній БД | PASS |
| Цілісність першого Backup і Restore, контрольні дані, незмінність джерела | PASS |
| RESTORE-01 у межах ізольованого сценарію, старий токен 401 і новий Login 200 | PASS |
| Ручний Save Existing Draft (API-12) | PASS |
| Новий regression test Rejected normalized no-op (API-17) | PASS |
| Повний PT-12 / TR-0261 | PARTIAL |
| Повний BACKUP-01 (8 циклів, rotation, ACL, scheduler) | PARTIAL |
| Production promotion / реальна БД | NOT RUN |
| pytest, Ruff, git diff --check для тестового diff | PASS |
| Фінальна перевірка двох файлів після збереження evidence | NOT RUN |

Незалежний Restore пройшов без обходу автентифікації та без змін реалізації. Початкові невдалі введення credentials зафіксовано як відхилення, а не приховано; дефект Restore не підтверджений. Завершення індивідуальної роботи не означає закриття G10. Рішення про приймання, commit та push залишається за Марком і командою.
