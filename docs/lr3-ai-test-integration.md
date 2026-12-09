# LR3-INT-08-R2 · Інтеграція прийнятих AI-тестів

## Мета та baseline

Проміжний набір складається з T0 і трьох функцій, прийнятих Тавдгірідзе Давидом без правок. Гілка lab03/integration, HEAD e87d7e6caa1b39f4751fd9d3307f2324110cd5fe, R0 26bb87039ccc0529627d6f0fb502fd52b35c148c, app tree 593c7eb31d8de32b0cc14677112a3d8814f166cb, початкове T0 tree c7d728937eb8cb06abe3ffb03a7c692b6775c654. До інтеграції tests/ збігався з HEAD.

Джерело коду — [первинна відповідь](../reports/lr3/t-ai-draft.txt), SHA-256 a84a448a7c329b02485c5aff03ca331a97d2b1c88e71b844938c205526a594ed. Підстава — [людське рішення](../reports/lr3/t-ai-human-review.txt), SHA-256 e34d2bec9114bba0131e8a2002e9b373c6e93b9452373d0c727c5a2beb6d2e29, і три ACCEPTED без необхідних змін у [реєстрі рев’ю](../reports/lr3/t-ai-review.csv).

## Інтегровані функції та межі

| Сценарій | Pytest node ID | Межа доказу |
|---|---|---|
| AI-01 | `tests/api/test_profile.py::test_rejected_phone_only_patch_preserves_initial_profile` | Відхилений PATCH та незмінність Profile. TR-0262 потребує окремого Create Application. |
| AI-02 | `tests/api/test_internships.py::test_draft_title_preserves_ascii_apostrophe_in_response_and_storage` | Точний U+0027 в одному Draft. Контроль із двома назвами залишається в кваліфікації M3. |
| AI-03 | `tests/api/test_catalogue.py::test_direction_filter_alone_matches_only_normalized_exact_value` | Ізольований normalized exact direction. Published helper готує передумову; достатність TR-0018 оцінюється після виконання. |

## Текстова, AST та Git-перевірки

Кожний модуль побайтно збігся з версією HEAD, доповненою двома порожніми рядками та відповідним блоком з первинної відповіді після нормалізації лише EOL блока. Перевірка підтверджує імена, аргументи, assertions, SQL, дані, Unicode та всі кроки. Python ast.parse без імпорту підтвердив синтаксис і структурний збіг усіх трьох функцій. AST усіх успадкованих top-level вузлів збігся з HEAD: Profile 25, Internship 24, Catalogue 30. У кожному модулі рівно один доданий вузол. Повний Git diff трьох файлів містить тільки додані функції та порожні рядки. Початковий Git tree T0 збережено, а робочий tests/ містить погоджене доповнення.

## План, зафіксований до запуску

1. У .venv-lr3 виконати цільовий pytest за трьома node IDs із таблиці та зафіксувати результат кожного.
2. Виконати повний збір через `.\.venv-lr3\Scripts\python.exe -m pytest --collect-only -q`. Прогноз — 328 успадкованих + 3 нових = 331, фактичний збір ще не виміряно.
3. Виконати повну регресію через `.\.venv-lr3\Scripts\python.exe -m pytest -q` і зберегти фактичні підсумки, warnings, тривалість та exit code.

## Фактичні результати

На етапі інтеграції статус був NOT RUN. Студент виконав цільовий збір (3), цільовий запуск (3/3 PASS) і повну регресію T0+AI (331/331 PASS). Збір підтвердив усі 328 T0 node IDs і рівно три погоджені додавання. G5 залишається OPEN. [Результати та докази](lr3-ai-test-results.md)
