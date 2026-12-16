# ЛР4 · Незалежне технічне відтворення DEV-оцінювання

Тимбота Гліб · 2026-12-16 · `lab04/evaluation` → `lab04/integration`. PR створюється з цієї гілки. Коміт тестів `7bdc691f7ab8787295cf924b95cb0b98c9dbd4ca`. SHA документаційного коміту доступний у PR.

Початкова версія INT-06 — опублікований `lab04-team-baseline`, `4d2c56dab1fd1a265dbc96892223ddf14d7dc4d0`. Git підтвердив цей SHA та його належність історії `origin/lab04/integration`. Вихідне завдання координатора ідентифікує саме цей тег. Звірено [вимоги §17](requirements.md#17-лр4--fr-lr4-t01--ai-assisted-technical-task-triage), [API-27](api-contract.md#api-27--triageinternship), [архітектуру §16](architecture.md#16-лр4--технічний-тріаж-fr-lr4-t01), план оцінювання та `internship-slice` v2 / M15. Дозволені й змінені лише `docs/lr4-review-evaluation.md`, `docs/lr4-independent-metrics.md` і `tests/unit/test_lr4_independent_metrics.py`.

Гіпотеза: повторні DEV-прогони дають однакові стабільні результати та 4/4 за трьома accuracy. Ручна перевірка та синтетичні fixtures фіксують знаменники й очікувану реакцію guard. [Розрахунки](lr4-independent-metrics.md).

| Перевірка | Фактичний очищений stdout або результат | Час стіни, с | Exit |
| --- | --- | ---: | ---: |
| Цільовий pytest | `90 passed in 0.50s` (шість нових cases), warnings 0 | 1,439 | 0 |
| DEV CLI | `dev 4 hlib-dev` | 0,502 | 0 |
| Повтор DEV CLI | `dev 4 hlib-dev-repeat` | 0,501 | 0 |
| Direct DEV | `category_accuracy=1.0, priority_accuracy=1.0, joint_accuracy=1.0` (витяг) | 0,300 | 0 |
| Ruff | `All checks passed!` | 0,093 | 0 |
| Прямий виклик freeze guard | `Missing freeze ref rejected (git exit 128)` | 0,326 | 0 |

Python 3.14.5, SQLite 3.53.1, Darwin arm64, pytest 9.2.0, Ruff 0.17.6, Pydantic 2.14.4. На цьому хості команди PowerShell відтворено з кореня у доступному віртуальному середовищі macOS. Наявний інтерпретатор і пакети повторно використано. Початковий Ruff та перша повторна перевірка виявили I001 у новому файлі через різний контекст сортування імпортів. Остаточний порядок перевірено від кореня. Перший допоміжний виклик guard мав помилку екранування Python-рядка і завершився до виклику guard. Виправлений виклик пройшов з очікуваним stderr `fatal: Needed a single revision` від Git.

Команди з кореня (`$PY` — Python 3.14.5 із віртуального середовища, `$OUT` — новий зовнішній каталог):

```sh
"$PY" -m pytest -q -p no:cacheprovider tests/unit/test_triage_metrics.py tests/unit/test_triage_rules.py tests/unit/test_lr4_independent_metrics.py
"$PY" -m scripts.evaluate_triage --dataset dev --run-id hlib-dev --output-dir "$OUT"
"$PY" -m scripts.evaluate_triage --dataset dev --run-id hlib-dev-repeat --output-dir "$OUT"
"$PY" -c 'from scripts.lr4_dev import evaluate; print(evaluate())'
"$PY" -m ruff check app tests scripts --select E4,E7,E9,F,I
git diff --check
git status -sb
```

Для direct фактично застосовано `json.dumps(evaluate(), ensure_ascii=False)` для машинної звірки. Для guard викликано `verify(TAG)` без CLI або контрольних даних, з перевіркою `CalledProcessError.returncode == 128`. Pytest cache вимкнено. Тести використовують синтетичні дані, `tmp_path`, mock Git і локальний disabled evaluator. Порівняння JSON виконано за всіма записами й усіма агрегатами після нормалізації run-id, ключа групи та вилучення виміряного `latency_ms`. У двох запусках `freeze_commit=null`, усі чотири ID, прогнози, картки, метадані спроб і стабільні показники збіглися. Медіана / максимум у мс були 0,171 / 1,778 та 0,167 / 1,715 відповідно.

На шляху DEV `TriageService.run(title, description)` отримує два поля до `score()`. Тест підмінює ID і обидва еталони при однаковому тексті та фіксує фактичні аргументи. Оцінка змінюється, прогноз і картки сталі. Для gate synthetic fixture перевіряє неправильний ref та брудний checkout до читання файлів. Прямий виклик підтверджує відсутність тега контрольного freeze в checkout. Перезапис перевірено на зайнятому run-id, байти sentinel незмінні. За кодом guard CLI виконується до створення каталогу й читання контрольних даних. План передбачає також точні Git-байти та рівність маніфесту на затвердженому SHA після freeze.

Це DEV і синтетична перевірка, з якої не виводиться якість на TEST або зовнішній LLM. TEST, A1–A4 та парне оцінювання не запускались. Особисте прийняття Глібом і незалежне рішення Миколи залишаються окремими. Codex підготував тести, команди, розрахунок і технічні висновки за фактичними результатами.
