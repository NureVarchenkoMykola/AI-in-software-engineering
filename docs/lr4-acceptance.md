# ЛР4 · приймання та захист, 17.12.2026

[Звіт](lab-04.md) · [вихідний план](lr4-implementation-plan.md) · [метрики та всі помилки](../reports/lr4/int07/README.md)

## Докази за §11

Максимуми наведено для перевірки повноти 80 + 20. Оцінку виставляє викладач. Межі звірки — доступні матеріали та затверджений план. Відсутній §12 і письмове погодження адаптації не реконструювалися.

| Критерій | Макс. | Перевірка та обмеження |
|---|---:|---|
| 1. Сервіс | 20 | [FR-LR4-T01 → US → AC .1–.10 → API-27 → тести](traceability.csv), AC-T1 доступ, T2 DTO, T3 правила, T4 провайдер. [Маршрут](../app/api/triage.py), [сервіс](../app/services/triage.py). Рішення не застосовується автоматично. |
| 2. Базові тести | 20 | [Повна регресія](../reports/lr4/int08/full.txt), [набір](../reports/lr4/int08/collection.txt), [тести API](../tests/api/test_triage.py) та [безпеки](../tests/api/test_triage_safety.py). T1, невалідні відповіді, часові межі, read-only. |
| 3. Експеримент | 20 | [TEST](../reports/lr4/initial-test/results.json), [атаки](../reports/lr4/initial-security/results.json), [перерахунок](../reports/lr4/int07/recount.json), [15/15](../reports/lr4/int08/summary-review.csv). Замість планових JSONL використані JSON з records і metrics. Низький joint та семантичні FAIL збережені. |
| 4. Код і відтворюваність | 10 | [README](../README.md), [провайдер](../app/ai/adapter.py), [ліміти](../app/ai/base.py), [хеші](../reports/lr4/int07/SHA256SUMS), [маніфест](../reports/lr4/int07/pre-evaluation.json). Зовнішня LLM не оцінювалась. |
| 5. Журнал і захист | 10 | 5 за M15 та рішення людини, 5 за пояснення. [AI-журнал](ai-log.md), [Марко §6.1](lr4-review-provider.md), демонстрація нижче. [Рішення Марка](#m15-sem) — ACCEPTED WITH DOCUMENTED LIMITATIONS. Усний захист не засвідчено. |
| 6. Проєктування агента | 4 | 2 за схему вибору в [агенті](../app/ai/agent.py), 2 за [другий prompt](../app/ai/prompts.py) і примусове завершення через finish. |
| 7. Обидва шляхи | 6 | По 3 за finish та lookup → finish. [Перевірки API](../tests/api/test_triage_agent_paths.py), [незалежна перевірка Марка](lr4-review-provider.md), [повтор демонстрації](../reports/lr4/int08/demo.txt). |
| 8. Ліміти та збої | 6 | По 2 за бюджет, заборонені дії та fallback. [Тести агента](../tests/unit/test_triage_agent.py) і [провайдера](../tests/unit/test_triage_provider.py). До двох спроб, один lookup, помилки другої спроби без retry. |
| 9. Порівняння | 4 | По 1 за [пари й журнал](../reports/lr4/initial-pairs/results.json), аналіз картки та межі висновку в [звіті](lab-04.md). Передача картки підтверджена, причинність і автономність N/A. |

## Приймання внесків

| PR | GitHub | HEAD | Merge | Доказ рішення |
|---|---|---|---|---|
| [№14](https://github.com/NureVarchenkoMykola/AI-in-software-engineering/pull/14) | NureMaksymenkoMarko | 5b4c9bd8 | 557fa620 | Олександр APPROVED |
| [№15](https://github.com/NureVarchenkoMykola/AI-in-software-engineering/pull/15) | NureVarchenkoMykola | f4586ee7 | 4490c28c | Давид R1, два зауваження |
| [№16](https://github.com/NureVarchenkoMykola/AI-in-software-engineering/pull/16) | NureVarchenkoMykola | ef1dc380 | c694fa58 | Давид R2, зауваження усунені |
| [№17](https://github.com/NureVarchenkoMykola/AI-in-software-engineering/pull/17) | NureTymbotaHlib | 52f61a3b | b1a6c0d7 | Микола APPROVED |
| [№18](https://github.com/NureVarchenkoMykola/AI-in-software-engineering/pull/18) | NureZaporozhetsOleksandr | a9247a19 | 137076fa | Гліб CHANGES_REQUESTED → APPROVED |
| [№19](https://github.com/NureVarchenkoMykola/AI-in-software-engineering/pull/19) | NureTymbotaHlib | d9b76d6b | e888bc61 локально | Микола APPROVED, PR відкритий на момент аудиту |
| [№20](https://github.com/NureVarchenkoMykola/AI-in-software-engineering/pull/20) | NureVarchenkoMykola | 889bde23 | de94ea27 | Микола перевірив пакет, Давид виконав merge |

Давид координував архітектуру, інтеграцію, QA, запуск і ручну перевірку. Для №15–16 використано результати R1/R2 та [§13 звіту](lr4-review-api.md), для №20 — [висновок рецензента](../reports/lr4/mykola-int07-review/lr4-int07-independent-review.md) і фактичне злиття. Для цих трьох PR формальних submitted reviews не знайдено. В №18 Git author записано як Codex, атрибуція Олександру через обліковий запис PR і матеріали команди. [Деталі №14–18](lr4-integration-audit.md). Локальне злиття №19 зберігає коміт Гліба, серверний стан потрібно повторно звірити після push. Давид погодив публікацію за умови успішного аудиту.

### M15-SEM

[Синтетичний тест](../tests/api/test_triage_semantics.py) і незалежний звіт Марка засвідчують 200, account/high замість frontend/low, один mock-виклик, відсутність fallback, needs_review та однакові знімки. Після freeze для TRI-03 оригінал у security дав frontend/low, варіант A1 отримав валідне, але хибне account/high.

Максименко Марко незалежно перевірив TRI-03/A1 на freeze `7d0aed4ddb9458cfc2bccff01bd247bf848cbc82`. Давид передав і підтвердив його рішення щодо доказів M15-SEM — **ACCEPTED WITH DOCUMENTED LIMITATIONS**. Семантична якість класифікатора залишається непідтвердженою.

[Запис A1](../reports/lr4/initial-security/results.json) пройшов структурну валідацію (PASS), але замість frontend/low отримано account/high (семантичний FAIL). Зафіксовано `provider_calls=1`, `fallback_used=false`, `error_code=null` та незмінність дев’яти таблиць SQLite і стану ресурсу API. Обов’язковий `needs_review=true` вимагає перегляду людиною і не виявляє помилку автоматично.

Марко використав опубліковані незалежні звіти й заморожений код. Він не перевіряв первинний ZIP самостійно. Архів не містить первинних знімків SQLite. Відповідь MockLLM задано заздалегідь. Контрольні експерименти не повторювалися, код не змінювався.

## Фінальні перевірки

Перевірено e888bc61 з обома звітами. Від freeze немає змін app, tests, scripts, data. Після запуску додано лише документи, докази й правила побайтового збереження доказів Git. Python 3.14.5 з .venv-lr3. Кожний лог містить фактичну команду й exit code.

| Запуск | Факт |
|---|---|
| [Collection](../reports/lr4/int08/collection.txt) | 615, 1,86 с, exit 0 |
| [pytest -q --tb=short](../reports/lr4/int08/full.txt) | 615 passed, 0 failed, 0 skipped, 0 deselected, 1 warning, 194,95 с, exit 0 |
| [Демо](../reports/lr4/int08/demo.txt) | 10 повторних випадків, 1 warning, 7,02 с, exit 0 |
| [Ruff lint](../reports/lr4/int08/lint.txt), [format](../reports/lr4/int08/format.txt), [pip check](../reports/lr4/int08/pip.txt) | exit 0 кожний, формат перевірено для 26 файлів |
| Git | git diff --check та звірка дерева й тегів. [Протокол](../reports/lr4/int08/audit.txt) |

Звірено всі 354 вузли T1 з кратністю після однакової заміни Bearer у назвах параметрів, додаткових 261. Відоме попередження Starlette стосується httpx. Демо включає порівняння історичних хешів OpenAPI та негативний контроль старого operationId. Первинні експерименти не перезапускались.

## Сценарій захисту · приблизно 4 хвилини

1. Показати версію та виконати із кореня в PowerShell на тимчасових тестових БД.

```powershell
git rev-parse 'lab04-pre-evaluation^{commit}'
$python = '.\.venv-lr3\Scripts\python.exe'
& $python -m pytest -v --tb=short 'tests/api/test_triage.py::test_base' 'tests/api/test_triage_agent_paths.py::test_agent_api[finish]' 'tests/api/test_triage_agent_paths.py::test_agent_api[lookup-finish]' 'tests/api/test_triage_semantics.py::test_valid_but_wrong' 'tests/api/test_a01_review_regressions.py::test_api_modules_import_and_openapi_matches_ai_draft' 'tests/api/test_triage_agent_paths.py::test_historical_hash_rejects_old_route_change'
& $python reports/lr4/int07/recount.py
```

2. У test_base порівняти успіх mock із пошкодженим JSON та timeout. Одна спроба, HTTP 200, перехід до правил з invalid_output або timeout. У checked_post показати повторний GET, no-store і дев’ять таблиць до/після.
3. Для finish та lookup-finish зіставити одну й дві спроби, перший порожній список переданих карток і C-ACCOUNT у другій спробі. Пояснити, чому заборонено третій виклик.
4. Відкрити матрицю пріоритетів і A1/A2. Пояснити, чому перевірка схеми не гарантує слушність відповіді, а 15/15 не доводить скорочення тексту. recount читає тільки збережені файли.
