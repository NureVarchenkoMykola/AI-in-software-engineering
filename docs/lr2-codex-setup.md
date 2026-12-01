# LR2 — Практичне налаштування Codex і Git workflow

Student Internship Manager · LR2-INT-03 · **план, NOT RUN**. Вибір способу: локальний Codex CLI, оскільки можна контролювати гілку, read-only permissions та evidence без доступу агента до GitHub write. IDE/desktop із тією ж локальною копією допустимі, якщо фактично підтримують repo skills і аналогічні обмеження. Cloud використовувати лише за окремим рішенням, перевіривши branch, sandbox та підтримку Skill; інтерфейс і права не припускаємо. Усі наведені команди Git/setup виконує студент, не агент. Нічого тут не підтверджує виконаний commit/tag.

## 1. Відкрити наявний GitHub repository

Репозиторій: https://github.com/NureVarchenkoMykola/AI-in-software-engineering. У попередньому аудиті main та lab01-spec вказували на `99b923126dee22e7f3d86cc503da8d196c60b059`; перевірити актуальний стан перед роботою, не припускати, що він не змінився.

- Встановити Git і Codex CLI за актуальною офіційною інструкцією https://learn.chatgpt.com/docs/codex/cli, авторизуватися у власному обліковому записі через підтримуваний спосіб. Не копіювати токен у репозиторій чи чат. Перевірити `codex --version` і `codex --help`. CLI має локальний repo context; окреме підключення GitHub до агента не потрібне, якщо Git clone вже є. Для IDE/desktop відкрити існуючу папку Git і перевірити фактичний root; для cloud за необхідності надати лише потрібний repo access через офіційний authorization workflow і не дозволяти автопуш.
- Якщо репозиторію ще немає локально, у PowerShell/Git Bash виконати:

```sh
git clone https://github.com/NureVarchenkoMykola/AI-in-software-engineering.git
cd AI-in-software-engineering
```

Якщо clone вже є — відкрити його корінь, не створювати інший поверх.

```sh
git rev-parse --show-toplevel
git remote -v
git status --short
git branch --show-current
git rev-parse HEAD
git fetch origin --tags
git rev-parse origin/main
git rev-parse lab01-spec^{commit}
git diff --name-status lab01-spec origin/main -- lb1/
```

Якщо PowerShell інтерпретує дужки, взяти `"lab01-spec^{commit}"` у лапки. Якщо dirty worktree, неправильний remote, змінений тег або несподівані зміни в lb1/ — STOP, не reset/force-push. Якщо origin/main пішов вперед, перевірити зміни команди, не переписувати їх. Для нової гілки з узгодженого origin/main (назва запропонована, перевірити відсутність колізії):

```sh
git switch -c lab02-preparation origin/main
```

Історичний `lb1/` і `pract 1-2/` не переносити, не редагувати, lab01-spec не пересувати.

## 2. Перенести канонічну документацію

Розпакувати попередній `student-internship-manager-lr2-baseline.zip` у сторонню папку. Із пакета скопіювати в корінь репозиторію папку docs/ з шістьма канонічними файлами, baseline-reconciliation.md, lr2-implementation-plan.md, instructor-approval-request.md. `audit/` — докази, рекомендовано зберегти разом з пакетом або в repo окремо після перегляду; якщо переносите, зберегти відносний шлях `audit/` для історичних посилань. Не копіювати SRS як нову редакцію, `.git`, .venv, секрети, DB. У LR2-INT-03 оновлено тільки ai-log.md з шести нормативних файлів; решта з попереднього архіву.

Розпакувати цей Skill пакет у сторонню папку. Скопіювати `.agents/skills/internship-slice/` у корінь репозиторію; dot-directory може бути прихована у файловому менеджері. Скопіювати чотири файли docs/ (ai-log.md замінює попередню канонічну копію, lr2-skill-selection.md, lr2-codex-setup.md, LR2-INT-03.md додаються); verification JSON у `docs/evidence/` за бажанням після перевірки. Якщо файл у repo відрізняється від відомого baseline — не перезаписувати, спочатку reconcile. Усі файли пакета мають цільові відносні шляхи.

## 3. Документаційний commit (після людського перегляду)

Спочатку перевірити вміст усіх нових та змінених файлів, не тільки git diff tracked. Окремий docs commit може містити baseline docs і draft setup evidence; Skill ще локальний draft, не фінальний v0 tag. При підготовці окремого Skill commit можна stage лише canonical baseline + нові docs спочатку; сам Skill додати після probes/approval.

```sh
git status --short --untracked-files=all
git diff -- lb1/ "pract 1-2/"
git diff -- docs/
git add docs/requirements.md docs/architecture.md docs/api-contract.md docs/traceability.csv docs/ai-log.md docs/lab-01.md docs/baseline-reconciliation.md docs/lr2-implementation-plan.md docs/instructor-approval-request.md docs/lr2-skill-selection.md docs/lr2-codex-setup.md docs/LR2-INT-03.md
git diff --cached --stat
git diff --cached
git commit -m "Prepare Lab 2 canonical documentation and skill protocol"
```

Не використовувати `git add .` на неперевіреній гілці; optional evidence stage окремо після очищення. Не фіксувати обіцянки як фактичні результати. Якщо потрібно, узгодити branch/PR із командою; push лише людиною після review. До завершення selection жодного backend commit.

## 4. Діагностика й discovery

З кореня repo запустити Codex у read-only режимі, перевіривши доступні параметри в CLI help:

```sh
codex --sandbox read-only --ask-for-approval never
```

Або відповідний read-only preset у фактичному клієнті. Не використовувати full access; відключити непотрібні інструменти/мережевий доступ агента. У підтримуваній інтерактивній CLI `/skills` показує доступні Skills; перевірити `internship-slice`, правильний repo path, відсутність однойменних копій у user/system scopes. Якщо не відображається — перевірити CWD/структуру, YAML, конфігурацію enabled, перезапустити клієнт; не встановлювати другу копію без потреби. Офіційний шлях repo root `.agents/skills/` підтверджено; локальна підтримка ще NOT VERIFIED. Перелік Skills ≠ доказ implicit selection.

Перший діагностичний запуск — промпт у §8. Він не є однією з шести проб. Якщо отримали тільки самозвіт про Skill, не позначати selection verified. Для версій Python/SQLite студент окремо може надати фактичний вивід без запису у DB:

```sh
python --version
python -c "import sqlite3; print(sqlite3.sqlite_version)"
```

На Windows за наявності Python launcher можна `py -3.14 --version` і `py -3.14 -c "import sqlite3; print(sqlite3.sqlite_version)"`. За відсутності launcher використати шлях до вибраного інтерпретатора з тими самими аргументами `--version` і `-c`. Орієнтир одного учасника за LR2-D-01 — Python 3.14.5 і SQLite 3.50.4. Це лише версії, не повний SQLite runtime preflight. Не встановлювати залежності/не створювати .venv під час цього етапу. Функціональні перевірки JSON, generated columns, FK, partial unique, journal policy в G2 після тегу. Ruff/pytest ще не запускати, app/tests відсутні.

## 5. Шість selection probes до фіксації v0

Протокол і дослівні запити: `docs/lr2-skill-selection.md`. Нова незалежна сесія для кожного, жодних `$skill`/ручного підкладання, read-only, before/after snapshot, очищений trace. Непідтверджений implicit choice — NOT VERIFIED. Якщо selection помилковий, уточнити description і повторити ті самі шість у нових сесіях, зберегти всі серії. Результати записати у lr2-skill-selection.md, ai-log.md, майбутній lab-02.md. Якщо немає підтримки — documented fallback за методичкою, не вигадувати 6/6.

## 6. Окремий Skill commit і tag (лише після gate)

Умови: фактичне погодження викладачем масштабу і власних зрізів (§Б.5), людське приймання документації та Skill, результати шести probes або погоджений documented fallback, чистий узгоджений documentation-only base. Зберегти фактичні докази й версію. Не створювати app/ або tests/ до цього. Команди лише як майбутня інструкція; якщо тег вже існує, STOP — не переміщувати і не створювати повторно.

```sh
git status --short --untracked-files=all
git tag --list lab02-skill-v0
git diff -- lb1/ "pract 1-2/"
git add .agents/skills/internship-slice/SKILL.md .agents/skills/internship-slice/references/slices.md docs/lr2-skill-selection.md docs/ai-log.md
git diff --cached --stat
git diff --cached
git commit -m "Freeze reviewed internship-slice skill v0"
git tag -a lab02-skill-v0 -m "Lab 2 skill v0 before implementation"
git rev-parse "lab02-skill-v0^{commit}"
git rev-parse HEAD
git status --short
```

Додаткові фактичні approval/review evidence stage окремо до tag. Перевірити, що HEAD і tag commit однакові, tag tree містить docs + обидва Skill файли; `git ls-tree -r --name-only lab02-skill-v0` і `git diff --name-status lab01-spec lab02-skill-v0` не повинні показувати новий implementation code або зміни lb1/. За потреби `git log --oneline lab01-spec..lab02-skill-v0` — тільки документаційні commits. Push гілки і tag — людиною після узгодження remote/PR; не force. Якщо інтеграція використовує squash/rebase, не втратити ancestry tag: погодити merge strategy до implementation, не рухати опублікований tag.

Після першого реального implementation commit перевірити людською командою `git merge-base --is-ancestor lab02-skill-v0 HEAD` (exit 0) та `git log --reverse --oneline lab02-skill-v0..HEAD`. Додатково перевірити перший code commit із `git log --reverse --oneline lab02-skill-v0..HEAD -- app/ tests/`, що він після tag і має правильне походження. Дата tag сама по собі не доказ ancestry. Зберегти хеші/вивід. До цього моменту не позначати перевірку як PASS.

## 7. Після gate — окремий майбутній етап, не поточна робота

Людина налаштовує Python 3.14/venv за LR2-D-01, сумісні FastAPI/Pydantic v2/uvicorn/httpx/pytest/Ruff та необхідні залежності, фіксує фактично перевірений lock. Не підбирати випадкові версії. Для SQLite 3.50.4 використовувати DELETE, доки виправлення WAL-reset bug не підтверджено. G2: preflight та minimal health/db, після чого M01–M14 строго за планом. Для конкретного implementation task — sandbox workspace-write з мінімальними доступами, без мережі/непотрібних MCP, exact allowlist/plan approval; agent сам запускає лише два дозволені validation commands після diff safety. Людина окремо перевіряє `git diff --stat`, `git diff`, untracked paths, pytest/Ruff, safety, контракт, потім commit. Вивід тестів, exit codes, hashes, timestamps, review disposition — фактичні й очищені. A01 під час M09; M07 experiment first, не генерувати no-AI branch. Skill v1 separate commit після досвіду A01. `lab02-implemented` — лише після реального завершення core. Див. план §6–10.

## 8. Готовий промпт для першого діагностичного запуску Codex

> Ти працюєш із наявним репозиторієм Student Internship Manager (NureVarchenkoMykola/AI-in-software-engineering). Поточна задача — READ-ONLY DIAGNOSTIC, не реалізація. Перевір фактичний root, remote, гілку, HEAD, status, наявність lab01-spec і незмінність lb1/ за доступними локальними доказами; не роби fetch/pull/push. Перевір наявність канонічних docs/requirements.md, architecture.md, api-contract.md, traceability.csv, lr2-implementation-plan.md, ai-log.md та .agents/skills/internship-slice/SKILL.md і references/slices.md. Перевір локальну форму Skill: frontmatter, name/description, кількість рядків, root path; якщо інтерфейс показує discovery, наведи фактичний доказ, інакше NOT VERIFIED. Це не implicit selection probe: не викликай Skill вручну і не зараховуй діагностику як автоматичний вибір. За доступності дозволені тільки read-only інспекції repo і перевірка версій Python/SQLite; не запускай код продукту, pytest або Ruff, не створюй DB, app/, tests/, venv, файлів, commits чи tags, не встановлюй пакети, не виконуй мережеві або руйнівні дії. Якщо перевірка потребує запису або додаткових прав — пропусти, познач NOT VERIFIED. Використовуй лише синтетичний/очищений контекст; не друкуй секрети або персональні дані. Поверни таблицю: check | factual evidence | VERIFIED / NOT VERIFIED / NOT RUN | blocker. Окремо вкажи фактичні версії, чи є незбережені зміни, чи доступний Skill та що потрібно людині для шести probes. Instructor approval OPEN, HUMAN REVIEW NOT VERIFIED, lab02-skill-v0 не створювати. Зупинись після звіту, без implementation plan/code.

## 9. Офіційні джерела (перевірено 30.11.2026)

- https://learn.chatgpt.com/docs/build-skills — repo discovery, YAML, implicit invocation, restart.
- https://learn.chatgpt.com/docs/codex/cli — CLI та актуальне встановлення.
- https://learn.chatgpt.com/docs/agent-approvals-security — read-only та approval policy.
- https://learn.chatgpt.com/docs/developer-commands — slash commands, `/skills` у підтримуваній версії.
- https://learn.chatgpt.com/docs/non-interactive-mode — `codex exec`, JSON output.
- https://developers.openai.com/blog/eval-skills — перевірка процесу і результату окремо.

Поточне середовище Codex не відкривалося, команди тут не виконані. Остаточні можливості клієнта, auth, branch і permissions перевіряє студент. GitHub не змінено.
