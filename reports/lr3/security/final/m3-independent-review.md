# Незалежне технічне рев'ю M3 — Тимбота Гліб

Дата: 2026-12-13. Технічний аналіз підготовлено Codex за дорученням Гліба. Особисте рішення Гліба від 2026-12-13: **ACCEPTED WITH DOCUMENTED LIMITATIONS** ([підтвердження](personal-confirmation.md)); автоматичної approval або merge PR #11 не виконано.

Перевірений evidence SHA: `2440b5f8a9dee635b68aa8801ad1691effbc75c0`, [PR #11](https://github.com/NureVarchenkoMykola/AI-in-software-engineering/pull/11). R0 `26bb87039ccc0529627d6f0fb502fd52b35c148c`, M3 `4731481284e323f5205e251ccfc81af618f7c5b2`, fixed `ab464ddb922145d7b4b2a8bcebd2acb173d0d0a2`, Frozen T1 `cdc855d527b829d3e01126769b393fabdd6f7daa`. Трасування: FR-16/18, AC-07.1/07.10, TR-0044/0053, API-15/16.

## Перевірені інваріанти

- M3 має єдиного очікуваного parent R0, fixed має parent M3. Для обох ranges diff містить тільки app/data/internships.py.
- M3 змінює лише insert_draft: literal U+0027 замінюється U+2019 у title перед parameter binding. _parameters не змінено; SQL-параметризацію збережено.
- Fixed відновлює exact R0 app tree. Тестові дерева незмінні; Frozen T1 має очікувані 354 cases.
- Перевірено всі 99 entries оригінального manifest проти Git blobs, а не локальних переписаних логів. Повний audit з hashes і paired source metadata — marko-evidence-audit.json.
- Повні node ID набори: author R0/T0 = mutation/T0, author R0/T1 = mutation/T1. Локальні R0 collections також збігаються.
- Qualification verified R0/M3/fixed підтверджує звичайну й апострофну назви на POST, GET та SQLite. Оригінальні control-r0/control-mutation не зараховані: source-import check був некоректний; є verified replacements.

## Фактичні результати автора

| run | exit | result |
| --- | --- | --- |
| control-r0-verified | 0 | QUALIFICATION PASS |
| control-mutation-verified | 0 | QUALIFICATION PASS |
| control-fixed | 0 | QUALIFICATION PASS |
| r0-t0 | 0 | -- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html; 328 passed, 1 warning in 124.54s (0:02:04) |
| r0-t1 | 1 | FAILED tests/concurrency/test_final_races.py::test_ct05_effects_in_both_history_tables[submit-first]; 1 failed, 353 passed, 1 warning in 125.32s (0:02:05) |
| r0-t1-retry-1 | 0 | -- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html; 354 passed, 1 warning in 133.57s (0:02:13) |
| mutation-t0 | 0 | -- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html; 328 passed, 1 warning in 113.81s (0:01:53) |
| mutation-t1 | 1 | FAILED tests/api/test_internships.py::test_draft_title_preserves_ascii_apostrophe_in_response_and_storage; 1 failed, 353 passed, 1 warning in 126.08s (0:02:06) |
| target-r0 | 0 | -- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html; 1 passed, 1 warning in 0.83s |
| target-fail | 1 | FAILED tests/api/test_internships.py::test_draft_title_preserves_ascii_apostrophe_in_response_and_storage; 1 failed, 1 warning in 0.91s |
| target-fixed-1 | 0 | -- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html; 1 passed, 1 warning in 0.94s |
| target-fixed-2 | 0 | -- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html; 1 passed, 1 warning in 0.65s |
| target-fixed-3 | 0 | -- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html; 1 passed, 1 warning in 0.67s |
| full-fixed-1 | 1 | FAILED tests/api/test_rbac.py::test_rbac_authenticates_all_product_roles_and_denies_wrong_roles[Moderator-403]; 1 failed, 353 passed, 1 warning in 117.16s (0:01:57) |
| full-fixed-2 | 0 | -- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html; 354 passed, 1 warning in 116.87s (0:01:56) |
| full-fixed-3 | 0 | -- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html; 354 passed, 1 warning in 117.82s (0:01:57) |
| ruff-fixed | 0 | All checks passed! |

Локальна M3 матриця Марка: T0 SURVIVED (328 passed); T1 KILLED (353 passed, 1 failed), цільовий oracle `tests/api/test_internships.py::test_draft_title_preserves_ascii_apostrophe_in_response_and_storage` окремо падає на round-trip назви. Цільовий baseline R0 проходить. Для fixed target/full цикли 2 і 3 обидва проходять; це два послідовні успішні повтори після збереженого первинного failure. Заявляється лише M3, не загальна командна mutation score.

## Обмеження, які не приховуються

Первинний R0/T1 дав 500 замість 201 у history submit-first, а full-fixed-1 — 500 замість 403 у Moderator RBAC. Ці failures поза цільовим apostrophe oracle, не використані як kill M3 й не названі виправленими. Повторні targeted controls пройшли; повний R0/T1 retry та fixed-2/3 пройшли. Першопричини нестабільності не встановлено.

Runner adaptations Марка обґрунтовані: canonical LF lock замість CRLF робочої копії; перевірка app.main.__file__ для namespace package; terminating Resolve-Path. Змін застосунку чи frozen tests для приховування failures не виявлено. Частина Windows pytest bytes потребує Windows-1252 fallback для англомовних summaries; raw bytes не змінені, hashes перевірені.

## Власне незалежне підтвердження

Повторено без змін опублікований control.py на трьох exact checkouts: всі exit 0. Повторено локальні повні R0/T0 та R0/T1 з matching node IDs; actual results — final-summary.md та local metadata. Порівняльний Bandit має нульову finding delta, Ruff для frozen T1 та fixed+T1 проходить. Результати Марка не видані за локальні прогони; повну mutation matrix і repeated full-fixed локально не повторено.

## Технічне рішення

**RECOMMEND ACCEPTED WITH DOCUMENTED LIMITATIONS**: дефект M3 кваліфікований, oracle виявляє потрібне спотворення, fix повертає exact R0 реалізацію, tests не змінено, два успішні target/full fixed цикли підтверджено. Початкові нецільові збої залишаються задокументованим обмеженням. Особисте приймання Глібом з документованими обмеженнями підтверджено 2026-12-13 у [записі підтвердження](personal-confirmation.md). Остаточне рішення координатора залишається окремою дією.
