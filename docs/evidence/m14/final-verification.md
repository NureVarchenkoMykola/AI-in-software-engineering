# G10 / M14 — фінальна інтеграційна перевірка LR2

Baseline після M13 — `4220331a2c6a33a0dfc5e7cc63199599d391d4ec`, гілка `lab02-preparation`. Початкове дерево відстежуваних файлів чисте. Папка `A01-human-review-evidence/` вже була невідстежуваною. Python 3.14.5, SQLite 3.50.4, pytest 9.2.0, Ruff 0.17.6. Чисте тимчасове середовище створено з незмінного `requirements-lock.txt`. Звірено всі 31 версію, `pip check` повідомив **No broken requirements found**. Це повторення Codex у чистому середовищі.

Теги `lab02-skill-v0` → `6b268b063cbd86a7ab83987281e0e81a885ad34f`, `lab02-ai-draft` → `e015405cdbf821096383f6e520885ead21b569bf`, `lab02-skill-v1` → `4fd42d5054321bf78ad4a139c9b3d6457a3c3706`. Робочий Skill збігається з v1. Підтверджено 13 файлів доказів M07 A та три оригінали A01, SHA-256 яких збігаються з LR2-INT-28. Фінальне незалежне рішення A01 — ACCEPTED. Автоматична активація Skill — NOT VERIFIED, застосовано ручний fallback. Формальне погодження масштабу викладачем — OPEN.

## Межі G10

Нормативні джерела — requirements §§5–6, API contract §§1–8, architecture §§6.1–6.5 і 9, traceability.csv TR-0267, TR-0295–0308 і TR-0309–0321, LR2-план §4 M14, §5.2 і G10. Перевірки виконуються на синтетичних SQLite-БД. G10 вимагає відтворюваного запуску, підтримки обслуговування, зіставлення фактичних доказів із 20 тематичними сценаріями, ручної демонстрації та окремого незалежного приймання. Статус останніх двох — NOT RUN / NOT VERIFIED відповідно.

## Обслуговування й наскрізні перевірки

| Перевірка | Реалізація, доказ і межа |
|---|---|
| BACKUP-01, TR-0297 | SQLite Backup API з джерелом тільки для читання, тимчасова копія на цільовому томі, integrity_check і foreign_key_check, атомарна публікація через hard link без перезапису. `tests/repository/test_backup_restore.py::test_backup_restore_preserves_records_and_invalidates_restored_token` і `tests/unit/test_cli_maintenance.py::test_backup_restore_cli_requires_authorization_and_offline_confirmation`. Мінімум LR2 перевірено. Ротація семи копій за вісім запусків, права реального хоста та scheduler потребують окремих доказів ЛР3. Каталог має бути захищений оператором. |
| RESTORE-01, TR-0298 | `restore-test --maintenance` готує окремий файл, перевіряє цілісність і анулює відновлені сесії до публікації. Тестовий запуск цього файла дає 401 за старим токеном, джерело й копія не змінюються. `tests/repository/test_backup_restore.py::test_restore_refuses_active_existing_and_invalid_paths_without_publication` додатково перевіряє відмову для пошкодженого файла та неприпустимих шляхів. Робочу БД не замінювали. |
| SESSION-RETENTION, TR-0321 | Чинний CLI видаляє до 100 сесій за виклик, якщо expiry або revoke строго старіший за сім діб. `tests/unit/test_cli_maintenance.py::test_retention_boundary_repeated_run_and_clock_failure` перевіряє межу, повтор, fail-closed і збереження дозволених записів. |
| SQLITE-PREFLIGHT, FK-01, ISO-01 | `tests/repository/test_runtime_preflight.py::test_runtime_sqlite_capabilities_and_rollback` перевіряє DELETE, FK, JSON, generated reference, partial UNIQUE, competing BEGIN IMMEDIATE та rollback. `::test_core_health_and_file_isolation_without_llm` перевіряє ізоляцію, health і повторне відкриття того самого файла. |
| HL-01, CORE-NO-LLM | Тест ядра запускає app factory, health, signup та захищений Dashboard без ключа LLM. Повний прогін ядра і Swagger доповнюють цей доказ. Самостійне розгортання за фінальним README та ручний показ залишаються окремими перевірками. |
| SECRET-01, ERR-01 | `tests/api/test_final_guards.py::test_lock_error_is_sanitized_and_distinct_from_business_conflict` перевіряє реальне блокування SQLite, sanitized 500 проти бізнес-409, відсутність секретів у response/logs та незмінність стану. `tests/api/test_auth.py::test_student_signup_stores_only_hash_and_digest` перевіряє збереження hash/digest. У tracked-шляхах немає кандидатів на DB, .env або файли ключів за перевіреними шаблонами. Повна інспекція секретів усієї історії та окрема ін’єкція failure для кожного запису ERR-01 — PARTIAL. |
| RBAC-ALL | `tests/api/test_final_guards.py::test_all_protected_routes_role_matrix` проходить API-04–25 для anonymous, Student, Company, Moderator і синтетичної сесії Admin. Окремі тести API-02/03 та позитивні, scoped і write-перевірки доповнюють матрицю. Матриця перевіряє допуск ролі через валідний transport, а scoped випадки перевіряються профільними тестами. |
| CLK-01, CLK-02, AUDIT-01 | `tests/api/test_final_guards.py::test_clock_regression_fails_closed_for_real_core_read_and_write` та `tests/api/test_rbac.py::test_expiry_exact_boundary_revocation_and_admin_exclusion` перевіряють fail-closed і межі строку. `tests/repository/test_history.py::test_history_orders_by_timestamp_then_committed_id_and_scopes_application` та продуктові переходи перевіряють UTC й порядок історії. Детекція регресії між перезапусками не підтверджена. |
| CT-05, CT-06 | `tests/concurrency/test_final_races.py::test_ct05_effects_in_both_history_tables[close-first]`, `[submit-first]`, `[concurrent]` перевіряють обидва порядки, одночасний запуск та обидві історії. `tests/api/test_auth.py::test_concurrent_signup_with_same_normalized_email` перевіряє race із різними ролями, один акаунт, один залежний запис та одну сесію. |
| REC-SG, REC-LI, REC-LO, REC-CA, REC-TR, REC-CI, REC-IT, REC-PA | `tests/api/test_final_recovery.py` має окремі функції `test_rec_sg_signup_recovers_with_explicit_login`, `test_rec_li_only_explicit_new_login_issues_a_token`, `test_rec_lo_checks_revocation_without_reusing_token`, `test_rec_ca_recovers_from_own_application_list_and_history`, `test_rec_tr_reads_scoped_transition_result`, `test_rec_ci_reads_own_list_then_details`, `test_rec_it_reads_current_state_without_private_access`, `test_rec_pa_reads_owned_fields_and_no_history_mutation`. Кожен набір перевіряє confirmed failure, unknown commit і response loss, окремі дозволені способи відновлення й одну спробу commit. |
| REC-SU, REC-MR | `tests/api/test_own_applications.py` — `test_rec_su_confirmed_precommit_failure_leaves_draft`, `test_rec_su_recovers_committed_submit_through_own_details`, `test_rec_su_response_loss_recovers_without_resubmitting`. `tests/api/test_notifications.py::test_rec_mr_dashboard_recovery_after_independent_failures` має ті самі три класи збою. Відновлення йде через авторизоване читання, без автоматичного replay. |

## Матриця 20 тематичних сценаріїв LR2

У стовпці доказів шлях і функція утворюють pytest node ID. Для параметризованих функцій наведено селектор групи. Статус стосується зазначеного критерію на рівні LR2 та не означає виконання відкладеного UI, розширеної fault matrix або performance suite.

| ID | Нормативні зв’язки | Докази | Статус і межа |
|---|---|---|---|
| LR2-T01 | API-01, NFR-05, HL-01, BACKUP-01, RESTORE-01 | `tests/repository/test_runtime_preflight.py::test_core_health_and_file_isolation_without_llm`; `tests/repository/test_db_init.py::test_reinitialization_preserves_data`; `tests/repository/test_backup_restore.py::test_backup_restore_preserves_records_and_invalidates_restored_token` | PARTIAL. Мінімальні API і копіювання перевірено. Фінальний README та незалежний показ ще очікуються. |
| LR2-T02 | FR-01, AC-10.1, SG-02 | `tests/api/test_auth.py::test_student_signup_stores_only_hash_and_digest`; `::test_password_limits_are_unicode_code_points`; `::test_signup_rolls_back_if_dependent_write_fails` | PASS для backend. Student, межі й atomic rollback. |
| LR2-T03 | FR-01, AC-10.2, CT-06 | `tests/api/test_auth.py::test_company_signup_links_owner_and_allows_equal_company_names`; `::test_public_signup_rejects_staff`; `::test_concurrent_signup_with_same_normalized_email` | PASS. Глобальна унікальність і один commit при гонці. |
| LR2-T04 | FR-02/03, AC-10.3–10.5, CLK-01, SESSION-RETENTION | `tests/api/test_auth.py::test_login_logout_and_independent_sessions`; `tests/api/test_rbac.py::test_expiry_exact_boundary_revocation_and_admin_exclusion`; `tests/api/test_final_guards.py::test_all_protected_routes_role_matrix`; `tests/unit/test_cli_maintenance.py::test_retention_boundary_repeated_run_and_clock_failure` | PASS для базових API та retention. Розширені transport/clock edges — ЛР3. |
| LR2-T05 | FR-04, CLI-01/02 | `tests/unit/test_cli.py::test_cli_bootstrap_and_staff_provisioning`; `::test_concurrent_bootstrap_creates_one_first_admin`; `tests/api/test_auth.py::test_public_signup_rejects_staff` | PASS для локального CLI і відмови у відкритому staff signup. |
| LR2-T06 | FR-05, AC-01.1–01.5, LWW-01/02 | `tests/api/test_profile.py::test_initial_profile_patch_omission_and_clear`; `::test_invalid_patch_is_atomic`; `::test_boundaries_and_normalized_noop`; `::test_concurrent_patches_merge_independent_fields` | PASS для own read/PATCH, validation, no-op та LWW. |
| LR2-T07 | FR-06, AC-02.1–02.7, CLOSED-01 | `tests/api/test_catalogue.py::test_catalogue_status_projection_role_and_order`; `::test_close_removes_catalogue_card_but_keeps_direct_details` | PASS для каталогу. |
| LR2-T08 | FR-07, AC-03.1–03.6, DT-16 | `tests/api/test_catalogue.py::test_search_uses_unicode_substrings_only_in_contract_fields`; `::test_all_filters_intersect_and_reset_keeps_catalogue_order`; `::test_catalogue_rejects_invalid_and_repeated_query_parameters` | PASS для API. Візуальна поведінка Reset та Empty State — відкладено UI. |
| LR2-T09 | FR-08, AC-04.1–04.5, CLOSED-02 | `tests/api/test_catalogue.py::test_deadline_is_inclusive_until_kyiv_midnight`; `::test_apply_reason_precedence_with_persisted_applications`; `::test_close_removes_catalogue_card_but_keeps_direct_details` | PASS для API eligibility. |
| LR2-T10 | FR-16, AC-07.1/07.2/07.7, AT-01 | `tests/api/test_internships.py::test_draft_creation_and_exact_owner_projection`; `::test_company_rbac_and_ownership`; `::test_patch_state_guard_and_rejected_comment`; `::test_patch_noop_and_omission_null_and_empty_semantics` | PASS для CRUD у нормативних межах. |
| LR2-T11 | FR-17, AC-07.3/07.7/07.8, I01/I02 | `tests/api/test_moderation.py::test_send_queue_rejection_and_resubmission`; `::test_invalid_commands_and_unknown_cycles_leave_rows_unchanged` | PASS для send/resubmit. |
| LR2-T12 | FR-19, AC-07.11–07.14, CT-04 | `tests/api/test_moderation.py::test_two_moderators_same_revision_only_one_commits`; `::test_reject_comment_boundary`; `::test_history_fault_rolls_back_whole_transition`; `tests/api/test_candidates.py::test_candidate_access_and_error_precedence` | PASS для контракту модерації та перевірених меж приватності. |
| LR2-T13 | FR-20, AC-07.6/07.9, CT-05 | `tests/concurrency/test_final_races.py::test_ct05_effects_in_both_history_tables`; `tests/api/test_application_resume.py::test_resume_preserves_draft_and_returns_eligibility`; `tests/api/test_application_save.py::test_save_draft_is_a_repeatable_no_op`; `tests/api/test_candidate_status.py::test_company_transitions_stay_valid_after_closure_and_expiry` | PASS для наскрізної взаємодії Close, Submit, Resume/Save та відбору. |
| LR2-T14 | FR-09/10, AC-05.1/05.2/05.8, AT-01 | `tests/api/test_applications.py::test_creation_returns_generated_reference_and_one_initial_event`; `::test_role_visibility_and_strict_input`; `::test_initial_history_error_rolls_back_whole_creation` | PASS. Draft і direct Submit з початковою подією. |
| LR2-T15 | FR-11, AC-05.3/05.4, CT-01 | `tests/api/test_applications.py::test_existing_application_status_controls_reapply`; `::test_simultaneous_draft_and_submitted_are_one_blocking_pair`; `tests/repository/test_db_init.py::test_application_reference_and_partial_unique_index` | PASS для блокувальної пари й reapply. |
| LR2-T16 | FR-12, AC-05.5/05.6/06.2, REC-SU | `tests/api/test_application_status.py::test_submit_preserves_reference_and_records_timestamp_once`; `::test_history_failure_rolls_back_submit`; `tests/api/test_application_save.py::test_save_draft_is_a_repeatable_no_op`; REC-SU за матрицею вище | PASS у межах погодженого recovery і LR2 API. |
| LR2-T17 | FR-14, AC-06.2–06.4, CT-03 | `tests/api/test_application_withdraw.py::test_withdraw_preserves_identity_and_submitted_at_after_expiry`; `::test_withdraw_rejects_terminal_state`; `tests/concurrency/test_application_races.py::test_withdraw_accept_has_one_winner` | PASS. Три переходи, stale/terminal і race. |
| LR2-T18 | FR-13/15/27, AC-06.1/06.5–06.9, AUDIT-01, CLK-02 | `tests/api/test_own_applications.py::test_own_list_orders_all_statuses_and_filters_only_owned_rows`; `::test_own_details_reads_status_and_history_from_one_snapshot`; `tests/repository/test_history.py::test_history_orders_by_timestamp_then_committed_id_and_scopes_application`; `tests/api/test_notifications.py::test_notification_state_survives_restart_and_fresh_login` | PARTIAL для ширшого часово-аудиторського критерію. Моделі читання, порядок і restart даних перевірено. Детекцію аномалій через restart не підтверджено. |
| LR2-T19 | FR-21/22, A05–09, PRIV-01/02, CT-03 | `tests/api/test_candidates.py::test_candidate_visibility_exact_projection_and_order`; `::test_candidate_profile_is_live_and_withdrawn_only_has_empty_main`; `tests/api/test_candidate_status.py::test_company_transitions_stay_valid_after_closure_and_expiry`; `::test_candidate_command_checks_scope_before_business_input` | PASS для проєкції, privacy та переходів. |
| LR2-T20 | FR-23/27, AC-08.8, TX-08/10, REC-MR | `tests/api/test_candidate_status.py::test_accept_rolls_back_if_history_or_notification_insert_fails`; `tests/api/test_notifications.py::test_dashboard_empty_owned_order_and_latest_unread`; `::test_notification_state_survives_restart_and_fresh_login`; REC-MR за матрицею вище | PARTIAL для повного G10. Автоматизований сценарій пройшов, незалежний фінальний прогін ще не надано. |

## Залишкові обмеження

- M07 — зафіксовано послідовний старт, тривалість AI-assisted N/A, частину первинних No-AI доказів не надано, підтвердження спостерігача PENDING. Історичні докази збережено.
- Розширені 74 клітинки, повні transport/fault і performance suites, ротація вісім запусків та scheduler — ЛР3. AI recommendation — ЛР4. Ручна демонстрація, незалежний фінальний прогін та приймання — PENDING.
- Операційний захист backup-каталогу та технічний режим підтверджує оператор. Restore готує окремий файл, ізолює відновлені сесії та забороняє перезапис. Робочий promotion не виконувався.
- Тривалість тестів характеризує тестовий прогін. NFR-01 потребує окремого навантажувального вимірювання.

## Виконані запуски

| Середовище і команда | Фактичний результат |
|---|---|
| Звичайне, `pytest -q --durations=10` | 309 passed, 1 warning in 333.41s, exit 0. Помилок збору немає. |
| Звичайне, фінальний цільовий pytest | 46 passed, 1 warning in 81.44s, exit 0. |
| Звичайне і чисте, `ruff check app tests --select E4,E7,E9,F,I` | All checks passed, обидва exit 0. |
| Чисте, pip install і pip check | 31 пакет із lock, версії звірено, No broken requirements found, exit 0. SHA-256 lock `b47241f2f2284bdd3261cb57ca240a7429e6566063652ce2b5c344f189d22e9e`. |
| Чисте, `pytest -q --durations=10` | 309 passed, 1 warning in 294.82s, exit 0. Помилок збору немає. |
| Git | `git diff --check` PASS. Нові файли перевірено окремо. `traceability.csv` — 370 записів, 23 стовпці, усі історичні execution_status залишено NOT RUN. |

Перший прогін обслуговування — 7 passed, 1 warning in 9.60s. Перший наскрізний — 41 passed, 1 failed, 1 warning in 76.27s, exit 1. Окремий повтор — 1 failed, 1 warning in 5.99s, exit 1. Дві виправлені передумови нового тесту RBAC — валідний порожній Create Draft замінено на запит із зайвим ключем, а для перевірки 404 модерації передано валідну команду за §5.3. Існуючі тести й продуктова поведінка при цих виправленнях не змінювались. Попередження — Starlette TestClient щодо httpx.

| Час | Фаза | Доказ |
|---|---|---|
| 3.96 с | setup | `tests/api/test_moderation.py::test_close_preserves_existing_applications_and_history` |
| 3.20 с | call | `tests/unit/test_cli.py::test_cli_bootstrap_and_staff_provisioning` |
| 2.66 с | call | `tests/api/test_profile.py::test_authentication_and_role_isolation` |
| 2.60 с | call | `tests/api/test_final_guards.py::test_all_protected_routes_role_matrix` |
| 2.52 с | setup | `tests/api/test_application_status.py::test_session_revocation_between_preflight_and_write` |
| 2.39 с | call | `tests/api/test_candidates.py::test_candidate_visibility_exact_projection_and_order` |
| 2.19 с | setup | `tests/api/test_profile.py::test_invalid_patch_is_atomic[invalid10]` |
| 2.16 с | call | `tests/api/test_health.py::test_health_reports_an_unusable_clock_after_successful_startup` |
| 2.11 с | setup | `tests/api/test_moderation.py::test_history_fault_rolls_back_whole_transition[close]` |
| 2.10 с | setup | `tests/api/test_moderation.py::test_reject_comment_boundary[None]` |

Половина десятки припала на setup. Найповільніші call-фази включають CLI provisioning, перевірки ролей і багатоопераційні fixtures. Ці тривалості відображають фази тестів і не вимірюють latency окремих маршрутів.

Десять найповільніших фаз у чистому середовищі

| Час | Фаза | Доказ |
|---|---|---|
| 3.77 с | setup | `tests/api/test_moderation.py::test_history_fault_rolls_back_whole_transition[close]` |
| 3.01 с | call | `tests/repository/test_runtime_preflight.py::test_core_health_and_file_isolation_without_llm` |
| 2.99 с | call | `tests/api/test_candidates.py::test_candidate_visibility_exact_projection_and_order` |
| 2.68 с | call | `tests/unit/test_cli.py::test_cli_bootstrap_and_staff_provisioning` |
| 2.48 с | call | `tests/api/test_profile.py::test_invalid_patch_is_atomic[invalid7]` |
| 2.44 с | call | `tests/api/test_final_guards.py::test_all_protected_routes_role_matrix` |
| 2.27 с | call | `tests/api/test_profile.py::test_authentication_and_role_isolation` |
| 2.26 с | setup | `tests/api/test_moderation.py::test_reject_comment_boundary[None]` |
| 2.17 с | setup | `tests/api/test_final_recovery.py::test_rec_lo_checks_revocation_without_reusing_token[unknown]` |
| 2.01 с | call | `tests/api/test_candidate_status.py::test_candidate_command_checks_scope_before_business_input` |

## Після приймання

1. Погодити окрему зміну traceability.csv. Зберегти IDs, заголовок, кількість рядків і нормативний зміст. Додати фактичні node IDs та посилання на артефакти за перевіреним зіставленням, залишити PARTIAL/NOT RUN/NOT VERIFIED і відкладення там, де бракує доказу.
2. Окремо погодити README.md та docs/lab-02.md. README має відтворити установку з lock, запуск на ізольованій БД, Swagger, локальний CLI та перевірки. Звіт ЛР2 має описати результати LR2-T01–20, M07, незалежне A01, зміни Skill v1 і залишкові обмеження.
3. Провести ручний показ на синтетичній БД: запуск, Student/Company/Moderator, каталог, подання, Accept, Dashboard/Mark Read, окрема копія backup/restore. Зафіксувати виконаний сценарій, SHA, час і спостерігача.
4. Незалежний учасник запускає чисте середовище з того самого SHA, звіряє M14 і докази, фіксує фактичні команди, exit codes, рішення та відкриті зауваження.
5. Підтвердити внесок кожного за Git diff/commit, авторством артефактів, експериментальними доказами й власним підтвердженням учасника. Одна лише кількість комітів не вимірює внесок.
6. Людина створює `lab02-implemented` тільки після прийнятого SHA, пройдених погоджених перевірок у звичайному й чистому середовищах, незалежного приймання, демонстрації та погоджених фінальних документів.

## Доповнення LR2-INT-36

Прийнятий програмний SHA M14 — 5800942839c6bfb9f9a8ea148dbc61d64d4bed23. Історію результатів M14 вище збережено. У поточній документаційній актуалізації pytest --collect-only -q зібрав 309 випадків, exit 0. Повторний повний прогін тут не потрібен для підтвердження вже зафіксованих запусків того самого програмного дерева. Перевірено точку запуску Uvicorn як factory та /health, /docs і /openapi.json через ASGI на тимчасовій БД: 200, 200, 200. Ручна демонстрація залишається NOT RUN.

### Комплектність

| Артефакт | Статус | Доказ або межа |
|---|---|---|
| Програмний код і автоматизовані тести | PRESENT | Прийнятий M14, 309 зібраних випадків і два зафіксовані прогони |
| README.md і docs/lab-02.md | PRESENT | Поточні документи, тест запуску README підтверджено на рівні ASGI |
| requirements-lock.txt | PRESENT | Незмінний lock, 31 версія з перевіркою чистого середовища |
| Skill v0 і Skill v1 | PRESENT | Контрольні теги й ручний fallback, автоматична активація NOT VERIFIED |
| AI-draft A01, незалежне рев’ю, remediation | PRESENT | e015405, три оригінали, 539650b, рішення ACCEPTED |
| experiment-lr2.csv і докази M07 | PARTIAL | Реєстр і докази A наявні; первинні докази B часткові, A time N/A, спостерігач PENDING |
| ai-log.md | PRESENT | Історія рішень, прогонів і обмежень |
| traceability.csv | PARTIAL | 53 PASS, 10 PARTIAL із реальними node IDs; 307 NOT RUN |
| Контрольні теги | PRESENT | lab01-spec, lab02-skill-v0, lab02-ai-draft, lab02-skill-v1 |
| lab02-implemented | MISSING | Створюється після фінального приймання |
| Командний внесок | PARTIAL | Git, огляд A01 та M07 підтверджують частину внеску; решта в team-contributions.md |
| Оригінал методички ЛР2 | NOT VERIFIED | Доступні план із посиланнями та історичний опис, окремого файла не знайдено |
| Незалежне G10, демонстрація, погодження викладачем | NOT VERIFIED / NOT RUN / OPEN | Плани готові, результати очікуються |

### Трасування після внесення доказів

SHA-256 до правки — 5f97eca59cfb7e594d4d3afe2d29641c1f06b289f4120aeb8822e37503c3eeae, після — 6f8d8e035d9bdddd46f05ec6b5fd953291767f130a14ebb46ca7d792077e3dca. Збережено 370 записів, 23 стовпці, їх порядок і унікальність trace_id та future_test_id. Оновлено лише execution_status і notes. Підстави — точні node IDs з collection та зафіксовані прогони M14, перевірені відповідно до змісту рядків. Усі нормативні поля, включно з TR-0160, збережено.

PARTIAL: BACKUP-01, ERR-01, AUDIT-01, HL-01, SECRET-01, CORE-NO-LLM, CLK-01, CLK-02, SQLITE-PREFLIGHT, ERR-P06. FAIL і NOT VERIFIED як значення execution_status не додавалися; незалежні, ручні та організаційні підтвердження обліковуються окремо. NOT RUN і фази LR3/LR4 зберігають історичне розмежування.

Підготовлено manual-demo-plan.md, independent-acceptance-plan.md і team-contributions.md у цьому каталозі. Тег lab02-implemented відсутній.
