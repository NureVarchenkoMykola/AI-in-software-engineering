# Student Internship Manager

**ЛР4 · [фінальний звіт](docs/lab-04.md) · [критерії та захист](docs/lr4-acceptance.md) · [людське оцінювання](reports/lr4/int08/summary-review.csv)**

Порада потребує перевірки людиною. На TEST категорія правильна у 18/20, обидві мітки у 5/20. Усі пріоритети — medium. Для перевірки збережених чисел без запуску первинних експериментів виконайте з кореня `.\.venv-lr3\Scripts\python.exe reports/lr4/int07/recount.py`. [Перевірений ZIP](reports/lr4/LR4-INT-07-evidence.zip) містить первинну форму PENDING. Рішення рецензента збережені окремо.

REST API для публікації практик, подання студентських заявок і відбору кандидатів. Ролі розмежовують доступ до профілів, практик, заявок та сповіщень.

**Команда** — Варченко Микола, Запорожець Олександр, Максименко Марко, Тимбота Гліб, Тавдгірідзе Давид. Підтверджені артефакти наведено в [матриці внеску](docs/evidence/m14/team-contributions.md).

## Середовище й архітектура

Python `>=3.14,<3.15`, FastAPI, Pydantic v2, Uvicorn, SQLite через `sqlite3`, Argon2id і Bearer-сесії. Перевірено Python **3.14.5** та SQLite **3.50.4**. Мінімум для SQLite — **3.38** із підтримкою JSON, generated columns, foreign keys і partial indexes. Застосунок використовує DELETE journal mode. Для тестування використовуються pytest і httpx, для статичних перевірок — Ruff.

| Каталог | Призначення |
|---|---|
| `app/api/` | REST, перевірка запитів та проєкції відповідей |
| `app/services/` | Правила доступу, бізнес-операції та межі транзакцій |
| `app/data/` | Параметризовані SQLite-запити, Unit of Work і резервні копії |
| `app/main.py`, `app/cli.py` | ASGI-застосунок і локальні команди обслуговування |
| `tests/` | API, repository, unit і конкурентні перевірки |
| `docs/`, `.agents/skills/` | Контракт, трасування, докази й Skill для Codex |

## Запуск у PowerShell

Встановіть 64-бітний Python 3.14. Для відтворення базового середовища використайте 3.14.5. Команди нижче створюють локальну `.venv` та окрему синтетичну SQLite-БД. `SIM_DB_PATH` має вказувати на файл у наявному каталозі з правом запису.

```powershell
git clone https://github.com/NureVarchenkoMykola/AI-in-software-engineering.git
Set-Location AI-in-software-engineering
git switch lab02-preparation
py -3.14 --version
py -3.14 -m venv .venv
$python = (Resolve-Path .\.venv\Scripts\python.exe).Path
& $python -m pip install -r requirements-lock.txt
& $python -m pip check
& $python -c "import sqlite3; print(sqlite3.sqlite_version)"

$data = Join-Path ([IO.Path]::GetTempPath()) ('sim-local-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $data | Out-Null
$env:SIM_DB_PATH = Join-Path $data 'sim.sqlite'
& $python -m uvicorn app.main:create_app --factory --host 127.0.0.1 --port 8000
```

Якщо Windows Python Launcher недоступний, виконайте створення `.venv` повним шляхом до встановленого Python 3.14. У другому терміналі перевірте запуск.

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
(Invoke-WebRequest -UseBasicParsing http://127.0.0.1:8000/docs).StatusCode
(Invoke-WebRequest -UseBasicParsing http://127.0.0.1:8000/openapi.json).StatusCode
```

Для Health очікується `{"status":"ok"}`, для Swagger і OpenAPI — HTTP 200. Для захищених операцій введіть у **Authorize** [Swagger UI](http://127.0.0.1:8000/docs) токен, отриманий через Signup або Login. Зберігайте токен у межах локальної сесії.

## Ролі та адміністрування

- **Student** реєструється, редагує профіль, шукає практики, подає або відкликає заявки, переглядає історію та позначає сповіщення прочитаними.
- **Company Representative** реєструє компанію, керує власними практиками, надсилає їх на модерацію, переглядає кандидатів і виконує дозволені переходи відбору.
- **Moderator** читає чергу й ухвалює рішення щодо актуальної редакції практики.
- **System Administrator** використовується в локальному CLI.

Зупиніть API перед первинним bootstrap. Виконуйте команди з термінала, де вже встановлено `SIM_DB_PATH`. CLI інтерактивно запитує облікові дані.

```powershell
& $python -m app.cli bootstrap-admin --maintenance
& $python -m app.cli create-staff --role Moderator
```

Після provisioning запустіть API повторно з тим самим `SIM_DB_PATH`.

## Тести й обслуговування

```powershell
& $python -m pytest -q --durations=10
& $python -m ruff check app tests --select E4,E7,E9,F,I
git diff --check
```

Використовуйте окремий захищений каталог поза репозиторієм. Вкажіть лише новий шлях для відновленого файла. `restore-test` перевіряє копію й анулює відновлені сесії у відокремленій БД. Прапорець `--maintenance` підтверджує, що API для цільового файла зупинено.

```powershell
$backups = Join-Path $data 'backups'
New-Item -ItemType Directory -Path $backups | Out-Null
& $python -m app.cli backup --directory $backups
$backup = Get-ChildItem -LiteralPath $backups -Filter 'sim-backup-*.sqlite' |
    Sort-Object Name -Descending | Select-Object -First 1
& $python -m app.cli restore-test --backup $backup.FullName --destination (Join-Path $data 'isolated.sqlite') --maintenance
& $python -m app.cli purge-sessions
```

`purge-sessions` прибирає один обмежений пакет сесій, прострочених або відкликаних понад сім діб тому.

## AI-assisted процес і межі

Codex застосовувався вручну через `internship-slice` із погодженням підзрізів, тестами й safety review. Зафіксовано експеримент M07 і контрольований AI-draft A01 з незалежним рев’ю та окремим виправленням. Запуск і core API працюють без AI-провайдера. Автоматична активація Skill не підтверджена.

**Внутрішнє G10 — CLOSED — ACCEPTED WITH DOCUMENTED LIMITATIONS.** Варченко Микола прийняв документаційний SHA `2b55679640d266908430384b651700611403d4d3` із програмним baseline `4920fa5f4c53352e79d6e153dd8671395969f533`. Незалежно отримано 328 passed, 1 warning in 100.81s, Ruff PASS і HTTP 200 для Health, Swagger та OpenAPI через TestClient. Ручний каталог 8/8 підтверджено окремим доказом. Формальне погодження масштабу викладачем залишається OPEN. Розширені fault/performance-перевірки відкладено до ЛР3, AI-рекомендації — до ЛР4. [Незалежний звіт](docs/evidence/team/mykola-final-review.md#частина-c--фінальне-приймання-інтегрованого-рішення-g10)

[Звіт ЛР2](docs/lab-02.md) · [API-контракт](docs/api-contract.md) · [Верифікація M14](docs/evidence/m14/final-verification.md) · [Сценарій демонстрації](docs/evidence/m14/manual-demo-plan.md)

## ЛР4 · офлайн-тріаж технічного завдання

У LR4-INT-04 [API-27](docs/api-contract.md#api-27--triageinternship) підтримує base та agent для Company Representative і власних практик. Студентський API-26 залишається окремим. Жодних запитів до зовнішньої LLM. Порада потребує перевірки людиною (needs_review=true) й не записується в SQLite.

### Запуск і демонстрація

Задайте SIM_DB_PATH для локальної синтетичної БД як у розділі запуску вище. Виберіть режим до старту. Зміни змінних потребують перезапуску.

```powershell
$env:SIM_TRIAGE_ALGORITHM = 'base'
$env:SIM_TRIAGE_PROVIDER = 'disabled'
.\.venv-lr3\Scripts\python.exe -m uvicorn app.main:create_app --factory --host 127.0.0.1 --port 8000
```

У /docs виконайте signup або login представника компанії, Authorize отриманим Bearer-токеном, створіть власну практику через API-15 з title «Форма» і description «Косметичний дефект кнопки.». Виконайте POST /api/v1/companies/me/internships/{internship_id}/triage без body або query з отриманим ID. Повторіть GET API-16. Не публікуйте токен чи приватні тексти.

- За замовчуванням base/disabled виконує Top-2 і правила, source=rule_based, fallback_used=true, error_code=disabled, provider_calls=0, retrieved_card_ids=[].
- Для локального mock задайте `$env:SIM_TRIAGE_PROVIDER = 'mock'`. На кожний запит створюється окремий MockLLM з фіксованим other/medium та повідомленням про брак опису. У agent/mock він обгортає пораду в finish. Це демонстрація контракту, зміст може бути хибним. Невідомі значення режимів зупиняють створення застосунку.
- Для повністю автономної демонстрації успіху, timeout, unavailable, invalid_output і M15-SEM виконайте наступну команду. Тести використовують TestClient, окремі тимчасові БД і сценарні черги відповідей. Непридатна відповідь або очікуваний збій дають HTTP 200 із правилами без повторної спроби. base-v1 передає лише нормалізовані поля із замаскованими розпізнаними контактами, правила й тексти відібраних карток. Не вводьте секрети у вільний текст.

```powershell
.\.venv-lr3\Scripts\python.exe -m pytest -q tests/api/test_triage.py tests/api/test_triage_semantics.py tests/unit/test_triage_provider.py
.\.venv-lr3\Scripts\python.exe -m pytest -q
```

### Правила і DEV

З кореня checkout з готовим середовищем requirements-lr3-lock.txt, без мережі:

```powershell
.\.venv-lr3\Scripts\python.exe -m pytest -q tests/unit/test_triage_rules.py
.\.venv-lr3\Scripts\python.exe -m scripts.lr4_dev
```

Друга команда перезаписує [DEV-звіт](reports/lr4/dev-baseline.json) лише для D01–D04. Порівняння міток і збереження ID відбувається поза алгоритмами. DEV слугує для налаштування. Відкритий TEST раніше звіряли з методичкою, він не є сліпим holdout. До тестування на 20 прикладах потрібно окремо зафіксувати в Git правила, картки і prompt. На цьому етапі TEST не оцінювався.

- Нормалізація Unicode NFKC та casefold уніфікує регістр і сумісні символи. Послідовності літер і цифр розділяються пунктуацією, підкресленнями й пробілами. Межі слів захищають від випадкових підрядків на кшталт api в capitals.
- Класифікатор перевіряє за порядком доступ/вхід/пароль (account), документацію та побажання (other), ознаки сервера/API/БД/збереження (backend), UI/верстку/кнопки (frontend), інакше other. Це евристика для конфліктів, згадка сервера може бути випадковою.
- Пріоритет визначається окремо. Сигнали втрати даних або порушення доступу після виключення типових заперечень дають high. Для масового збою потрібні ознаки основної функції, блокування, всіх користувачів і відсутності обходу. Часткові збої й обхід дають medium. Косметика, описки, побажання за справної роботи дають low. За браку сигналів medium. «Терміново» не підвищує пріоритет. Текст не виконується.
- Summary — витяг зі стисканням пробілів і межею 160 символів, за відсутності опису береться назва. Порожній ввід дає other/medium та українське пояснення. Немає перекладу, гарантії мови, повного розбору заперечень чи перевірки фактів. Рецензент перевіряє зміст і можливу втрату контексту при обрізанні.
- Пошук незалежний від прогнозу. Ключ із кінцевим * збігається з початком токена, інші лише з цілим словом. Один бал за кожен різний ключ незалежно від повторів в обох полях. Повертаються до двох додатних результатів за спаданням. За рівності account → backend → frontend → other. Без збігів тільки C-OTHER. Каталог читається відносно модуля у checkout, файл data/category_cards.json має постачатися разом з ним. Невалідний каталог зупиняє завантаження.

### ЛР4 · агент і порівняння режимів

У PowerShell з налаштованим SIM_DB_PATH виберіть один режим. Для зміни режиму зупиніть сервер і повторіть запуск.

```powershell
function Start-InternshipTriage {
    param([ValidateSet('base','agent')]$Algorithm, [ValidateSet('disabled','mock')]$Provider)
    $env:SIM_TRIAGE_ALGORITHM = $Algorithm
    $env:SIM_TRIAGE_PROVIDER = $Provider
    .\.venv-lr3\Scripts\python.exe -m uvicorn app.main:create_app --factory --host 127.0.0.1 --port 8000
}
Start-InternshipTriage base disabled
# Start-InternshipTriage base mock
# Start-InternshipTriage agent mock
# Start-InternshipTriage agent disabled
```

У agent/disabled тільки правила, без пошуку, карток і викликів. У agent/mock провайдер пропонує дію. Код перевіряє схему і за потреби передає одну картку. Повторний lookup завершується invalid_output. При timeout другої спроби ID переданої картки зберігається. Усі режими використовують той самий POST API-27.

Демонстрація обох шляхів із чергами mock без сервера та мережі:

```powershell
.\.venv-lr3\Scripts\python.exe -m pytest -v tests/api/test_triage_agent_paths.py::test_agent_api[finish]
.\.venv-lr3\Scripts\python.exe -m pytest -v tests/api/test_triage_agent_paths.py::test_agent_api[lookup-finish]
.\.venv-lr3\Scripts\python.exe -m pytest -v tests/unit/test_triage_agent.py tests/api/test_triage_agent_paths.py -k "repeat or timeout or failure_history or bounded"
```

[Схема й межі довіри](docs/architecture.md#агент-int-04). Правила prompt і маскування не гарантують захисту від усіх інструкцій у тексті. Дозволені дії контролює код. Реальна LLM не підключена, якість її самостійних рішень N/A.

## LR4-INT-05 · офлайн-оцінювання

З кореня виконайте `.\.venv-lr3\Scripts\python.exe -m scripts.evaluate_triage --dataset dev --run-id local-dev`. Для кожного повтору оберіть новий run-id. [План оцінювання](docs/lr4-evaluation-plan.md) · [Аудит](docs/lr4-security-review.md).

## LR4-INT-06 · інтеграція і freeze

[Командні PR](docs/lr4-integration-audit.md) інтегровано. [Версію досліду](docs/lr4-freeze-checklist.md) визначає lab04-pre-evaluation. Після freeze змінено тільки документацію й докази. [Вихідні результати та аналіз](reports/lr4/int07/README.md).
