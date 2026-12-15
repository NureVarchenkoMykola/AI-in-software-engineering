# ЛР4 · відтворення T1 на Windows, 15.12.2026

Baseline 3381a23422445dc7bdc8b8daedb862295233c723, [перевірка дерев](lr4-repository-audit.md). Запуск із кореня в PowerShell. У sandbox VIRTUAL_ENV порожня, python у PATH не знайдено, базовий інтерпретатор .venv повернув Access denied. Після дозволу викликано конкретні python.exe. Обидва імпортують app з поточного checkout. Git ls-remote також потребував дозволу після помилки Schannel.

## Залежності

Обидва середовища — CPython 3.14.5 AMD64, SQLite 3.50.4, pip 26.1.1, FastAPI 0.165.1, Pydantic 2.14.4, pydantic_core 2.50.5, Starlette 1.10.0, httpx 0.29.0, Uvicorn 0.55.0, pytest 9.2.0, Ruff 0.17.6. pip check в обох не виявив порушень. Встановлень і оновлень не було.

- Рекомендовано .venv-lr3. Compare-Object для pip freeze і requirements-lr3-lock.txt без різниць (39 пакетів, SHA-256 lock C5B31B1F597D3E294294A8C659FCFFD523E06709B81A2EE8217B4E199EC0064D).
- .venv містить 31 збіжну залежність та editable student-internship-manager 0.1.0. Відсутні bandit 1.9.4, coverage 7.18.0, markdown-it-py 4.3.0, mdurl 0.1.2, pytest-cov 7.1.0, PyYAML 6.0.4, rich 15.0.0, stevedore 5.10.0. Цей прогін перевіряє функціональні тести без повного інструментарію ЛР3.

## G2 · повний набір без фільтрів

[Команда ЛР3](../reports/lr3/mutations/m1/r0-t1.metadata.json) і додатковий запуск за [README](../README.md) з тривалістю десяти найповільніших операцій.

```powershell
.\.venv-lr3\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pytest -q --durations=10
```

| Середовище і вивід | Passed | Failed | Skipped | Warnings | Час pytest, с | Exit |
|---|---:|---:|---:|---:|---:|---:|
| [.venv](../reports/lr4/t1.txt) | 354 | 0 | 0 | 1 | 243.01 | 0 |
| [.venv-lr3](../reports/lr4/t1-lr3.txt) | 354 | 0 | 0 | 1 | 231.89 | 0 |

PASS в обох випадках. По одному StarletteDeprecationWarning з fastapi/testclient.py щодо використання httpx у starlette.testclient. Залежності залишено за lock. PowerShell 2>&1 | Tee-Object зберіг повний вивід у UTF-16LE з локальним шляхом попередження, читати через Get-Content. Exit отримано з $LASTEXITCODE. Прогони частково перекривалися, час не є порівняльним бенчмарком. Без повтору coverage, Bandit чи мутацій. Тести й app не змінювалися.
