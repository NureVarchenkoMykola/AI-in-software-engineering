# INT-05 · локальні докази

Вхід 68214101dbeeeef839d0abc7cfc5338af6c0d798, lab04/integration. lab03-verified^{commit} = 3381a23422445dc7bdc8b8daedb862295233c723. Python 3.14.5, .venv-lr3. AGENTS.md у репозиторії не знайдено. SHA-256 за Get-FileHash, дані не змінено.

- DEV BF29384F1D195B60D1DE06A81F6AC868D65147D2C3F4299E8A7A6F5C29DCED3D
- TEST 1DD0AED607E6D6AFBD50307E4A41D9B72CD0E3D69FB69BD8239B7F954E1362B3

```powershell
.\.venv-lr3\Scripts\python.exe -m pytest -q tests/unit/test_triage_rules.py tests/unit/test_triage_provider.py tests/unit/test_triage_agent.py tests/api/test_triage.py tests/api/test_triage_semantics.py tests/api/test_triage_agent_paths.py tests/unit/test_triage_metrics.py tests/unit/test_lr4_evaluation.py tests/api/test_triage_safety.py
.\.venv-lr3\Scripts\python.exe -m pytest -q tests/api/test_triage_safety.py::test_dev_rejected --tb=short
.\.venv-lr3\Scripts\python.exe -m ruff check app tests scripts --select E4,E7,E9,F,I
.\.venv-lr3\Scripts\python.exe -m ruff format --check scripts/evaluate_triage.py scripts/lr4_freeze.py scripts/lr4_metrics.py scripts/lr4_pairs.py scripts/lr4_security.py tests/unit/test_triage_metrics.py tests/unit/test_lr4_evaluation.py tests/api/test_triage_safety.py
```

[215 passed](int05-focused.txt) і [1 додатковий D01](int05-d01.txt), exit 0, без failed та skipped. Кожний запуск містить StarletteDeprecationWarning щодо httpx. D01 перевірено окремо після додавання тесту на штучно встановлений стан Rejected, без перевірки переходу. Нових випадків 20. [Ruff](int05-ruff.txt) та [format](int05-format.txt) exit 0 після автовиправлення двох порушень і форматування. Bandit викликано як python -m bandit -f json з явним переліком files у [зведенні](int05-bandit.json), exit 1. [Оцінка всіх findings](../../docs/lr4-security-review.md).

[Команди](../../docs/lr4-evaluation-plan.md), exit 0. [DEV](int05-dev/results.json) base/disabled по 4/4 за трьома accuracy і Hit@2, macro-F1 1, 0 спроб, schema N/A, плановий fallback 4/4, аварійний 0/4. [DEV agent/mock](int05-mock/results.json) перевіряє фіксований finish. [SYN](int05-security/results.json) 5 API-запитів. Для синтетичного тесту чотирьох комбінацій правильності очікування і факт 2/4, 2/4, 1/4, Hit@2 2/4, macro-F1 1/6, медіана 4, максимум 9. У тесті спроб 1/3 валідних, 2/2 аварійних fallback.

Production, старі тести та спільні fixtures не змінювалися. Повна регресія запланована на INT-06. Нове coverage не вимірювали. [INT-04](int04-checks.md) збережено з маскуванням тестового токена в першому traceback. Контроль і людський review PENDING.
