# LR3-INT-08-R3 · Результати виконання T0+AI

## Мета, baseline і середовище

Верифіковано PowerShell-прогони Тавдгірідзе Давида. Цільовий лог підтверджує Python 3.14.5, pytest 9.2.0 і .venv-lr3. Гілка lab03/integration, HEAD e87d7e6caa1b39f4751fd9d3307f2324110cd5fe, R0 26bb87039ccc0529627d6f0fb502fd52b35c148c, app tree 593c7eb31d8de32b0cc14677112a3d8814f166cb, початкове T0 tree c7d728937eb8cb06abe3ffb03a7c692b6775c654. Skill v1 4fd42d5054321bf78ad4a139c9b3d6457a3c3706. SHA-256 lock c5b31b1f597d3e294294a8c659fcffd523e06709b81a2ee8217b4e199ec0064d.

## Людські рішення та результати

Тавдгірідзе Давид прийняв AI-01–03: 3 ACCEPTED, 0 MODIFIED, 0 REJECTED. У цільовому логу кожен із трьох погоджених node IDs має PASSED. [Рішення](../reports/lr3/t-ai-human-review.txt) · [Реєстр](../reports/lr3/t-ai-review.csv) · [Node IDs](lr3-ai-test-integration.md)

| Команда pytest | Результат | Час pytest, с | Stopwatch, с | Exit |
|---|---|---:|---:|---:|
| --collect-only -q із трьома node IDs | 3 collected | 1.45 | — | 0 |
| -vv із трьома node IDs | 3 passed | 2.89 | 3.9225985 | 0 |
| --collect-only -q | 331 collected | 1.31 | — | 0 |
| -q | 331 passed | 154.35 | 162.6366181 | 0 |

Одна warning у кожному логу. Обидва виконання: 0 failed, 0 errors, 0 skipped. У collection logs warning наведено в секції warnings summary. Exit codes і stopwatch нових прогонів повідомлено в термінальному виводі студента окремо від чотирьох логів. Codex звірив збережені докази без повторного запуску.

## Порівняння node IDs та метрик

Усі 328 унікальних node IDs T0 присутні в тому самому порядку. Множина різниці містить лише три погоджені ID, які також збігаються з цільовим збором. Видалених, перейменованих, дубльованих чи незапланованих cases немає.

| Набір | Collected | Passed | Warnings | Pytest, с | Stopwatch, с |
|---|---:|---:|---:|---:|---:|
| T0 | 328 | 328 | 1 | 341.03 | 357.0392496 |
| T0+AI | 331 | 331 | 1 | 154.35 | 162.6366181 |

Приріст 3 випадки, приблизно 0.9146%. Спостережувана різниця часу −186.68 с за pytest і −194.4026315 с за stopwatch. Причину не встановлено. Поодинокі прогони не дають підстав приписувати різницю трьом тестам або робити статистичний висновок. Coverage T0+AI, coverage T1 та mutation score — NOT MEASURED. [T0](lr3-baseline-results.md)

## Цілісність тестового коду й доказів

| Файл у tests/api/ | SHA-256 |
|---|---|
| test_profile.py | 491dc55c26c6addaddfba7d0f81b1ce96d1ab285a7d4d4ffd5e1fc3e909dd4ff |
| test_internships.py | a5a28453237f25709ed8009697c5b483d9cc13112e87fa75bc6b678488afa56c |
| test_catalogue.py | aae88dcd3116b97c8e35b4f7629751cde56e5b66f32dd618e0735b04b40568d6 |

Збіглися всі три надані контрольні суми, вихідні блоки після нормалізації EOL і AST. Успадкований префікс кожного тестового файла побайтно збігається з HEAD, успадковані AST-вузли збережені. Початковий T0 tree зафіксований у Git, робочий набір розширено трьома функціями.

| Лог у reports/lr3/ | Байти | CRLF | SHA-256 |
|---|---:|---:|---|
| pytest-ai-collect.log | 1618 | 11 | 7f10a0b193b66f6a3641525eea2ce469629ced647678e2e46a19d33a13cb5d10 |
| pytest-ai-targeted.log | 2626 | 19 | 36a0cd1a1018c03949699ffa2903bb092c2865abd75c88c194d3a448b1882fbc |
| pytest-t0-plus-ai-collect.log | 61998 | 339 | 8ee887bcda22658a4e7321f3f90286d511853e5cb16f2963a7914e80bda7c487 |
| pytest-t0-plus-ai.log | 1898 | 12 | 551047140487ba7bef15524b839c168cd022a9ce35838fd4034ee72e8119e78c |

Усі чотири логи мають UTF-16LE з BOM, CRLF і локальні абсолютні шляхи. Git attributes: text unset, whitespace cr-at-eol, filter та working-tree-encoding unspecified. Хеші з фільтрами й без них збігаються. UTF-16 може обмежувати текстовий перегляд у GitHub. Перед публікацією врахувати локальні шляхи та зберегти оригінальні байти. [Маніфест](../reports/lr3/ai-execution-sha256.txt)

## Попередження, межі AC та відкриті питання

StarletteDeprecationWarning стосується httpx у TestClient. Попередження є у T0 і нових логах. Залежності збережено. За результатами цих запусків виправлення R0 не знадобилося.

- AI-01 підтверджує відмову phone-only PATCH і незмінність student_profile. TR-0262 потребує окремого створення Application.
- AI-02 підтверджує точний U+0027 через POST, owner GET і SQLite. Повнота AC-07.1/07.10 лишається поза цим тестом. Дві назви залишаються в кваліфікації M3.
- AI-03 підтверджує trim, Unicode casefold і точний збіг самостійного direction. Інші комбінації фільтрів поза цим сценарієм.

**READY FOR ACCEPTANCE.** G1–G4 CLOSED, G5 OPEN до індивідуальних внесків, G6–G10 OPEN. Особисті підтвердження ролей PENDING. Перед freeze T1 потрібні рішення щодо всіх 22 PARTIAL AC-поверхонь. LR3-INT-09 потребує окремого завдання.
