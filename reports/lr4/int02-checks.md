# LR4-INT-02 · локальна перевірка

База 5844b0a73b9edc4415f117c74d65b1c08c2e2386. HEAD:app і HEAD:tests перед зміною збігалися з [аудитом](../../docs/lr4-repository-audit.md), обидва SHA-256 JSONL підтверджено. Python 3.14.5, .venv-lr3. Нижче фінальні запуски після додавання п’яти тестів контексту. Усі exit 0.

```powershell
.\.venv-lr3\Scripts\python.exe -m pytest -q tests/unit/test_triage_rules.py
.\.venv-lr3\Scripts\python.exe -m pytest -q tests/api/test_internships.py tests/unit/test_catalogue_predicates.py
.\.venv-lr3\Scripts\python.exe -m scripts.lr4_dev
.\.venv-lr3\Scripts\python.exe -m ruff check app/ai/schemas.py app/ai/cards.py app/ai/rules.py scripts/lr4_dev.py tests/unit/test_triage_rules.py
.\.venv-lr3\Scripts\python.exe -m ruff format --check app/ai/schemas.py app/ai/cards.py app/ai/rules.py scripts/lr4_dev.py tests/unit/test_triage_rules.py
.\.venv-lr3\Scripts\python.exe -X utf8 <HOME>/.codex/skills/.system/skill-creator/scripts/quick_validate.py .agents/skills/internship-slice
git diff --check
```

| Перевірка | Результат |
|---|---|
| Нові unit | 80 passed in 0.61s, 0 failed/skipped, без warnings |
| Наявні internships і catalogue | 44 passed in 12.76s, 0 failed/skipped, 1 StarletteDeprecationWarning щодо httpx |
| [DEV](dev-baseline.json) | category, priority, joint по 4/4. Повторний evaluate() збігається з JSON |
| Ruff | All checks passed, 5 files already formatted |
| Skill | Skill is valid! Зіставлено тіло попередніх зрізів з Git без змін. Автоматичний selection не перевірено |
| CSV | 390 унікальних записів по 23 поля, попередній вміст збережено. TR-0371–0390 охоплюють 10 AC. 13 UNIT PASS збігаються з іменами функцій через AST, 7 NOT RUN |
| Git | Перевірка whitespace PASS |

Повний T1 відкладено до інтеграції API-27 в INT-03. Ізольовані модулі не імпортуються чинним застосунком, спільні компоненти й тестову конфігурацію не змінено. TEST не запускався. Це перевірка чернетки, не незалежне приймання.
