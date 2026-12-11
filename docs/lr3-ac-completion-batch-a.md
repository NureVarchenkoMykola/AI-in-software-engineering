# LR3-INT-10-R2 · Покриття AC, пакет A

Гілка lab03/g6-coverage, starting HEAD d49e9615346cf9f54586883d7f3027cf360a7fe5, R0 26bb87039ccc0529627d6f0fb502fd52b35c148c. Add-only diff. Побайтний префікс і AST усіх успадкованих декларацій у чотирьох модулях збіглися з HEAD. Усі 335 попередніх node IDs збережено в тому самому відносному порядку. Нових залежностей і змін застосунку немає. [Вимоги](requirements.md) · [API](api-contract.md) · [Трасування](traceability.csv)

| ID | Норми | Новий оракул |
|---|---|---|
| P01 | FR-02/03, AC-10.3, TR-0003, API-03 | Два випадки. Signup Company або штатне provisioning Moderator, Login 200 і no-store, рівно token/expires_at/role, точна роль, непорожній токен, відповідність persisted session за digest, expires_at та TTL 24h, успішний GET дозволеного ресурсу. Існуюча signup_app використовує штатний час, TTL звірено між persisted timestamps. |
| P02 | FR-09, AC-04.3, TR-0025, API-08/09 | API-09 створює Submitted, API-23 проводить три переходи до Accepted. До спливу дедлайну Create повертає APPLY_ACCEPTED, після перетину межі Kyiv — 409 APPLY_EXPIRED. Одна Accepted заявка, усі application rows та history збережені. |
| P04 | FR-19/27, AC-07.4/07.5, TR-0047/0048, API-07/21 | Фактичні Reject і Approve, ідентичний Internship ID. Student GET без фільтрів повертає 200 до й після: ID відсутній після Reject і є єдиним видимим після Approve. Реальне виправлення places та ревізія поточного циклу. |
| P09 | FR-03/05/16, LR1-AC-14, TR-0153, API-06/17 §5 | Валідний JSON і transport. Для Profile та Internship: missing/invalid token 401, wrong role 403. Missing Internship з invalid payload 404. Own Closed з invalid payload 422, із валідним payload 409. Точні codes, відсутність синтетичного вводу у відповідних помилках, повні snapshots профілю, практик та історії незмінні. Рівність foreign/missing 404 залишається в T0. |
| P10 | FR-19, AC-07.12, TR-0269, D-81, API-21 §5.3 | Відхилено перший цикл, виправлено places, підтверджено поточний Pending Review і revision +1. Approve зі старим відомим revision повертає 409 і рівно code/message без приватних полів. HUM-02 збережено. |

Повні шість node IDs наведено у [цільовому зборі](../reports/lr3/ac-completion/batch-a/targeted-collect.log). Сирі логи й JSON зберігають команди, час, коди, SHA-256 тестових модулів та baseline.

| Перевірка | Результат | Pytest | Зовнішній час | Exit |
|---|---|---:|---:|---:|
| Цільовий збір | 6 collected | 0.93 с | 1.672 с | 0 |
| Цільове виконання всіх п’яти сценаріїв | 6 passed, 1 warning, 0 failed/errors/skipped | 4.92 с | 5.913 с | 0 |
| Повний збір | 341 унікальний node ID, точна дельта 6 | 0.74 с | 1.479 с | 0 |

Python 3.14.5, SQLite 3.50.4, pytest 9.2.0, усі 39 версій збігаються з lock. Відома StarletteDeprecationWarning стосується httpx у TestClient. Нові тести використовують синтетичні fixtures та tmp_path SQLite. Підтверджених FAIL або підозр на дефект за цими прогонами немає. [Цільовий лог](../reports/lr3/ac-completion/batch-a/targeted.log) · [Повний збір](../reports/lr3/ac-completion/batch-a/full-collect.log) · [SHA-256](../reports/lr3/ac-completion/batch-a/SHA256SUMS)

Рішення: пакет A готовий до людського рев’ю. Цільовий доказ обмежений сценаріями таблиці. Остаточні AC-статуси й трасування очікують приймання. P03/P05–P08, HUM-05 та уточнення scope залишаються окремими. Повна регресія не виконувалася. G5/G6 OPEN, T1 NOT FROZEN.


## Focused Oracle Review · LR3-INT-10-R2-R1

Координатор прийняв P01, P02, P04, P09 і P10. Обов’язкових змін коду немає.

- P02: 2026-06-30 20:59:59.999999Z відповідає 2026-06-30 23:59:59.999999+03:00 у Europe/Kyiv. Через одну мікросекунду 2026-06-30 21:00:00Z відповідає 2026-07-01 00:00:00+03:00. Це перший прострочений момент. P02 доводить пріоритет APPLY_EXPIRED. Нормативний HTTP 409 для APPLY_ACCEPTED підтверджено успадкованим test_existing_application_status_controls_reapply[Accepted]. stored(path) охоплює всі рядки application і application_status_history.
- P09: SQL-встановлення Closed створює синтетичний стан із неповною історією для ізольованої перевірки PATCH guards. Штатний перехід Draft → Closed цим тестом не перевіряється. Порядок: session → role → scoped lookup → payload validation → state guard. Успадкований foreign/missing test доповнює оракул. Знімки охоплюють student_profile, internship та internship_status_history.

Збережені результати Batch A: 6/6 targeted PASS, 341 унікальний node ID, 335 успадкованих ID та 6/6 збігів SHA-256. Повну регресію 341 випадку не виконували.
