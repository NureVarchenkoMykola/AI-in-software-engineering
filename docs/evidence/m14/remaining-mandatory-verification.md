# LR2-INT-51 · Залишкові обов’язкові перевірки

Базовий HEAD — `f7e754a9900b83f09eb830b67b7977b804e864ae`. Тести використовують синтетичні SQLite-БД у `tmp_path` та fixture-годинники з узгодженими wall-clock і monotonic. Повні знімки містять рядки Application, Application history, Accepted notifications, Internship та Internship history.

| Критерій | Доказ | Межа доказу |
|---|---|---|
| TR-0171 / MAT-APP-15 | `tests/api/test_application_status.py::test_owned_draft_cannot_transition_to_accepted`. Власник викликає чинний API-13 з Draft → Accepted. Очікується 409 STATE_CONFLICT і повна рівність знімків. | Компанійський scoped 404 для Draft має окреме чинне покриття. |
| TR-0216 / MAT-INT-11 | `tests/api/test_moderation.py::test_invalid_commands_and_unknown_cycles_leave_rows_unchanged`, `tests/api/test_internships.py::test_patch_state_guard_and_rejected_comment[Draft]`, `tests/api/test_internships.py::test_patch_noop_and_omission_null_and_empty_semantics`. | Доказ через доступну множину цілей команд, чинну відмову guard і розмежування PATCH. Прямої команди Draft → Draft немає. |
| TR-0236 / MAT-INT-51 | `tests/api/test_moderation.py::test_close_preserves_existing_applications_and_history`. Після Published → Closed команда send_for_review з expected Closed дає 409 STATE_CONFLICT. Перевіряється повна рівність знімків. | Підтверджується недоступність повторного відкриття через Send. Прямий виклик Closed → Draft відсутній. |
| TR-0268 / STALE-01 | `tests/api/test_candidate_status.py::test_reject_with_stale_under_review_expectation_preserves_interview`. API-23 на Interview отримує Under Review → Rejected, повертає 409 STALE_STATE та залишає знімок незмінним. | Точний сценарій із CSV. |
| TR-0042 / TC-AC-06.8-API | `tests/api/test_own_applications.py::test_details_project_connected_persisted_history_without_writes`. Draft → Submitted → Under Review → Interview. Перевіряються persisted previous/new, зв’язність, UTC час та роль. API-11 повертає Interview і впорядковану історію з рівно трьома полями на подію. GET зберігає знімок. | previous_status перевіряється у SQLite. Публічний HistoryEvent зберігає new_status, changed_at, initiator_role. |

## Доказ guard для TR-0216

API-18 має цілі Pending Review для Send і Closed для Close. API-21 має фіксовані цілі Published та Rejected. Для фактичної Draft service guard дозволяє Send лише за виконання передумов і відхиляє Close з STATE_CONFLICT. Негативний тест порівнює persisted рядок та історію. Окремі PATCH-тести перевіряють редагування у Draft і нормалізований no-op. Успішне редагування або no-op не є status command і не доводить перехід Draft → Draft.

## Рекомендації до фінального доказового аудиту

- TR-0171 і TR-0268 можуть стати PASS за результатами цільового та повного прогонів і приймання.
- Для TR-0216 і TR-0236 погодити, чи достатній доказ через реальний service guard, фіксовані цілі й незмінність стану замість виклику з точною парою.
- Для TR-0042 координатор погодив технічний комбінований доказ. Очікується формальне підтвердження, що persisted previous_status разом із чинною API-11 проєкцією задовольняє рядок. Публічна схема та SRS збережені.

Статуси traceability у цьому зрізі збережено. G10 залишається відкритим.

## Фактичні прогони

Windows, Python 3.14.5. Pytest запущено з `-p no:cacheprovider`.

| Набір | Результат | Exit code |
|---|---|---:|
| Три нові node IDs і посилений тест закриття, наведені в таблиці | 4 passed, 1 warning in 4.21s | 0 |
| Усі чотири змінені тестові файли та два наявні PATCH node IDs для TR-0216 | 64 passed, 1 warning in 48.62s | 0 |
| Ruff E4,E7,E9,F,I | All checks passed | 0 |
| Повний pytest | 328 passed, 1 warning in 180.66s | 0 |
| git diff --check | PASS | 0 |

Warning у pytest — наявна депрекація httpx у Starlette TestClient. Автоматичних ітерацій виправлення — 0.
