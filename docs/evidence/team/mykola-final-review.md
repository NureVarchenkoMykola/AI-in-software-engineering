# Звіт з рецензування та приймання — Варченко Микола

- **Рев'юер:** Варченко Микола
- **Робоча гілка:** `lab02/final-mykola-review`
- **Базовий commit:** `8f671ab6ba4d2f9bc63572cbdf3263670db1d2e5`

---

## Частина B.1 — Незалежне рев'ю та приймання підзрізу A01 (`Draft -> Submitted`)

- **Статус:** **ACCEPTED**
- **Початковий AI-draft SHA:** `e015405cdbf821096383f6e520885ead21b569bf` (тег `lab02-ai-draft`, без змін)
- **Remediation SHA:** `539650b` (`fix: address A01 review findings REV-A01-01 and REV-A01-02`)
- **Повні артефакти рев'ю у репозиторії:**
  - Первинний звіт (`Python 3.13.5`): `docs/evidence/a01/human-review.md`
  - Доповнення (`Python 3.14.10`): `docs/evidence/a01/human-review-addendum.md`
  - Фінальне приймання remediation: `docs/evidence/a01/human-review-final.md`
- **Підсумок перевірки:**
  - `REV-A01-01` (перейменування `InternshipService.list` -> `list_company_internships` для усунення затінення вбудованого `list`): **RESOLVED**.
  - `REV-A01-02` (винесення спільних HTTP-хелперів у `app/api/http.py` та усунення міжроутерної залежності): **RESOLVED**.
  - Регресійні перевірки у `.venv314` (`Python 3.14.10`): цільовий `pytest` (`23 passed`), повний `pytest` (`184 passed`), `Ruff` (`All checks passed!`), `git diff --check` (`PASS`).

---

## Частина B.2 — Незалежне Code Review патча Тимботи Гліба (`DEF-LR2-01` / `ERR-P03`)

- **Дата перевірки:** 07.12.2026
- **Гілка / PR:** `lab02/final-hlib-http-errors` (PR #1)
- **Base SHA:** `8f671ab6ba4d2f9bc63572cbdf3263670db1d2e5`
- **Target SHA:** `18ead08752fd9807f6a58cc549366d14710f75d8`
- **Середовище перевірки:** чистий ізольований checkout (`git worktree add --detach`) на точному target SHA `18ead08752fd9807f6a58cc549366d14710f75d8`, віртуальне середовище `.venv314` (`Python 3.14.10`, залежності з `requirements-lock.txt`).

### 1. Перевірка allowlist та diff

Перевірено `git diff --name-status 8f671ab6ba4d2f9bc63572cbdf3263670db1d2e5 18ead08752fd9807f6a58cc549366d14710f75d8`:
- `M app/api/http.py`
- `M app/main.py`
- `A docs/evidence/team/hlib-http-errors.md`
- `A tests/api/test_http_errors.py`

Усі зміни знаходяться виключно в межах погодженого allowlist (`TEAM-01`). Нормативні документи, наявні тести, lock-файл та чужі артефакти не змінено.

### 2. Перевірка відповідності вимогам (особистий огляд diff)

- **Нормативний HTTP 405 envelope та збереження `Allow` (`DEF-LR2-01`, `ERR-METHOD_NOT_ALLOWED`):** у `app/api/http.py` додано вузький обробник `handle_http_exception` та зареєстровано у `create_app` (`app/main.py`). Для `exc.status_code == 405` повертається `error_response(405, "METHOD_NOT_ALLOWED", "Метод недоступний")` із збереженням усіх заголовків винятку (`response.headers.update(exc.headers or {})`), зокрема `Allow` та `Cache-Control: no-store`. Перевірено на 5 маршрутах, включно з `PUT /health` (`Allow: GET`) та `API-07` (`PUT /api/v1/internships`, `Allow: GET`).
- **Fallback інших `HTTPException`:** для будь-яких статусів, відмінних від `405` (`401`, `403`, `404`, `409`, `422`, `500`), обробник делегує виконання штатному `fastapi.exception_handlers.http_exception_handler` без зміни стандартної поведінки FastAPI та unmatched-route 404.
- **`ERR-P03` (`API-17`):** регресійним тестом `test_err_p03_foreign_and_missing_patch_have_identical_envelopes` підтверджено, що `PATCH` чужої існуючої практики та неіснуючої практики з однаковим невалідним тілом повертають побайтово ідентичні відповіді `404` (`{"code":"NOT_FOUND","message":"Ресурс не знайдено"}`) без витоку даних про існування ресурсу та без мутацій БД.
- **Candidate Projection (`API-22` / `API-23`):** тестом `test_api22_api23_openapi_candidate_projection_has_exactly_seven_fields` підтверджено відповідність `/openapi.json` (`listCandidates`, `commandCandidate`, `additionalProperties: false`, рівно 7 дозволених полів у `CandidateRepresentation` для `candidates` і `withdrawn_history`) та доступність Swagger UI (`/docs`).

### 3. Фактичні результати запуску у `.venv314` (`Python 3.14.10`)

- **Цільовий `pytest`** (`.\.venv314\Scripts\python.exe -m pytest -q ..\sim-hlib-review\tests\api\test_http_errors.py`):
  - **Результат:** `13 passed, 1 warning in 2.97s` (exit code `0`)
- **Повний `pytest`** (`.\.venv314\Scripts\python.exe -m pytest -q ..\sim-hlib-review`):
  - **Результат:** `322 passed, 1 warning in 95.95s` (exit code `0`)
- **Ruff** (`.\.venv314\Scripts\python.exe -m ruff check ..\sim-hlib-review\app ..\sim-hlib-review\tests --select E4,E7,E9,F,I`):
  - **Результат:** `All checks passed!` (exit code `0`)
- **`git diff --check`** (`8f671ab6ba4d2f9bc63572cbdf3263670db1d2e5 18ead08752fd9807f6a58cc549366d14710f75d8`):
  - **Результат:** вивід порожній, пробільних діагностик немає (exit code `0`)

### 4. Зауваження, обмеження та рішення

- **Findings:** блокувальних або мінорних зауважень немає. Наявне попередження `StarletteDeprecationWarning` щодо `httpx` походить від чинних зафіксованих версій залежностей у `requirements-lock.txt` і не стосується змін патча.
- **Limitations:** рев'ю підтверджує коректність патча `18ead08752fd9807f6a58cc549366d14710f75d8` відносно бази `8f671ab6ba4d2f9bc63572cbdf3263670db1d2e5`, але не замінює фінальне інтеграційне приймання `G10` після злиття всіх командних патчів. Код Гліба не змінювався, merge не виконувався.
- **Рішення:** **ACCEPTED** (патч готовий до інтеграції).

---

## Частина C — Фінальне приймання інтегрованого рішення (G10)

- **Дата перевірки:** 07.12.2026
- **Гілка:** `lab02-preparation`
- **Фінальний документаційний SHA (`HEAD` `origin/lab02-preparation`):** `2b55679640d266908430384b651700611403d4d3`
- **Програмний інтегрований SHA:** `4920fa5f4c53352e79d6e153dd8671395969f533`
- **Середовище перевірки:** чистий ізольований checkout (`git worktree add --detach`) на точному фінальному SHA `2b55679640d266908430384b651700611403d4d3`, нове ізольоване віртуальне середовище `.venv` (`Python 3.14.10`, `SQLite 3.50.4`), залежності встановлено з `requirements-lock.txt` (`31` пакет).

### 1. Звірка цілісності комітів та артефактів

- Перевірено `git diff --name-status 4920fa5f4c53352e79d6e153dd8671395969f533 2b55679640d266908430384b651700611403d4d3`: між програмним інтегрованим SHA та фінальним `HEAD` змінено виключно 9 файлів документації й трасування (`README.md`, `docs/ai-log.md`, `docs/evidence/m14/catalogue-filter-evidence.json`, `docs/evidence/m14/final-verification.md`, `docs/evidence/m14/independent-acceptance-plan.md`, `docs/evidence/m14/manual-demo-plan.md`, `docs/evidence/m14/team-contributions.md`, `docs/lab-02.md`, `docs/traceability.csv`). Програмний код, тести та `requirements-lock.txt` не змінювалися.
- Перевірено наявність та узгодженість фінального звіту `docs/evidence/m14/final-verification.md`, плану приймання `docs/evidence/m14/independent-acceptance-plan.md`, журналу AI `docs/ai-log.md`, звіту ЛР2 `docs/lab-02.md` та матриці трасування `docs/traceability.csv`.

### 2. Фактичні результати незалежних перевірок

- **Перевірка залежностей (`pip check`):** `No broken requirements found.` (exit code `0`).
- **Повний `pytest` (`.\.venv\Scripts\python.exe -m pytest -q --durations=10`):** `328 passed, 1 warning in 100.81s` (exit code `0`).
- **Ruff (`.\.venv\Scripts\python.exe -m ruff check app tests --select E4,E7,E9,F,I`):** `All checks passed!` (exit code `0`).
- **`git diff --check`:** вивід порожній, пробільних зауважень немає (exit code `0`).
- **Матриця трасування (`docs/traceability.csv`):**
  - Всього записів: `370`, колонок: `23` (збігається з очікуваним);
  - `PASS`: `154`;
  - `PARTIAL`: `53`;
  - `FAIL`: `0`;
  - `NOT RUN`: `163`;
  - `NOT VERIFIED`: `0`.
- **Контрольний запуск FastAPI на ізольованій тимчасовій БД (`with TestClient(create_app(AppConfig(db)))`):**
  - `GET /health` -> `200` (`{'status': 'ok'}`);
  - `GET /docs` -> `200`;
  - `GET /openapi.json` -> `200`.

### 3. Зауваження, обмеження та рішення

- **Findings:** блокувальних зауважень або дефектів не виявлено. Наявне попередження `StarletteDeprecationWarning` щодо `httpx` пов'язане із зафіксованими версіями у `requirements-lock.txt` та не є дефектом коду.
- **Limitations:** перевірка підтверджує цілісність та працездатність фінального стану `2b55679640d266908430384b651700611403d4d3` в ізольованому середовищі; фінальний тег не створювався і gate G10 самостійно не закривався відповідно до регламенту приймання.
- **Рішення:** **ACCEPTED** (рекомендовано до фінального закриття G10).