# LR3-INT-09 · Проміжна інтеграція HUM-01–04

## Мета, база та внески

Контрольована локальна інтеграція об’єднала чотири персональні сценарії на спільному baseline `7e5031eb276454a5a95c26212c1925846ba9ac9b`. R0 — `26bb87039ccc0529627d6f0fb502fd52b35c148c`. Початкове дерево T0 — `c7d728937eb8cb06abe3ffb03a7c692b6775c654`, T0+AI — `619db86d7cdc59057fba674cd742f21b7249ad9d`. Гілка `lab03/g5-integration`, інтегрований HEAD `de63655a80c598a805edc6dfd782ba7f53456261`, дерево app `593c7eb31d8de32b0cc14677112a3d8814f166cb`, дерево tests `730cb6b1cbc441377f77332a1f79951274e6ff63`.

| Сценарій | Учасник і гілка | Персональний SHA | Node ID |
|---|---|---|---|
| HUM-01 | Тавдгірідзе Давид, lab03/david-tests | 9f0ad97e302546c48ce6ce3295622240aa34ade7 | `tests/api/test_moderation.py::test_allowed_actions_follow_internship_lifecycle` |
| HUM-02 | Варченко Микола, lab03/mykola-tests | a30110de91a5c0c09b6cd207bdc98bfab1f140d3 | `tests/api/test_moderation.py::test_stale_approve_preserves_current_pending_review` |
| HUM-03 | Запорожець Олександр, lab03/oleksandr-tests | e835196fbfafb5f1b112b5c30af56283ac058362 | `tests/api/test_internships.py::test_incomplete_draft_can_be_corrected_after_rejected_send` |
| HUM-04 | Максименко Марко, lab03/marko-tests | 730d746e3a1cc3c297fdf8fee103eaa5e8a2fe2b | `tests/api/test_applications.py::test_rejected_profile_patch_does_not_prevent_application_draft_creation` |

[HUM-01](evidence/team/david-lr3-hum01.md) · [HUM-02](evidence/team/mykola-lr3-hum02.md) · [HUM-03](evidence/team/oleksandr-lr3-hum03.md) · [HUM-04](evidence/team/marko-lr3-hum04.md)

## Аудит та порядок злиття

LR3-INT-09-R1 підтвердив HUM-01 і нормативний оракул HUM-02, але зафіксував локальний BLOCKED для HUM-02 через прогалини доказів. R3 за рішенням координатора переніс допустимі прогалини до командного приймання та підтвердив готовність до контрольованої інтеграції HUM-02–04. Ці висновки є локальними результатами рев’ю.

У R4 після інтегрованого HUM-01 (`1b597fbe18697f2c35bbac66324077cccd68d178`) злиття виконано у порядку HUM-03 (`6291dfb6d669496b49f45387846bd85d9eccba8b`), HUM-04 (`1e6c1460fe4489af060633b053b2faa15b68f95f`), HUM-02 (`de63655a80c598a805edc6dfd782ba7f53456261`). Конфлікт додавання в кінець test_moderation.py вирішено збереженням базового вмісту та обох точних доповнень. Побайтна й AST-звірки підтвердили чотири HUM-функції, збереження T0 та AI-01–03. Усі чотири персональні SHA — предки HEAD.

## Спільні перевірки

| Перевірка | Результат | Час інструмента, с | Зовнішній час, с | Exit |
|---|---|---:|---:|---:|
| R4 collection | 335 унікальних node IDs | 1.57 | 3.46 | 0 |
| R4 targeted HUM-01–04 | 4 PASS, 1 warning | 3.54 | 4.49 | 0 |
| R5 повна регресія | 335 PASS, 0 failed/errors/skipped, 1 warning | 149.76 | 156.82 | 0 |
| R5 Ruff E4,E7,E9,F,I | PASS, All checks passed! | — | 0.246 | 0 |

Збір підтвердив усі 331 ID T0+AI і 332 ID персонального HUM-01 в тому самому відносному порядку. Дельти складаються лише з погоджених HUM-функцій. R5 повторно звірив логи та metadata R4 і використав наявний збір та цільовий прогін. [Збір](../reports/lr3/integration/g5-interim-collect.log) · [Цільовий прогін](../reports/lr3/integration/g5-interim-targeted.log) · [Регресія](../reports/lr3/integration/g5-interim-regression.log) · [Ruff](../reports/lr3/integration/g5-interim-ruff.log) · [Середовище](../reports/lr3/integration/g5-interim-environment.json) · [SHA-256](../reports/lr3/integration/g5-interim-sha256.txt) · [Інвентар файлів](../reports/lr3/integration/g5-interim-inventory.json)

R5 виконав через .venv-lr3 команди `python -m pytest -q` та після PASS `python -m ruff check app tests --select E4,E7,E9,F,I`. Єдине попередження — StarletteDeprecationWarning щодо httpx у TestClient. Ruff 0.17.6 завершився без findings. Metadata фіксує фактичні команди, час, вихідні коди та SHA. Артефакти UTF-8 без BOM, із початковими LF або CRLF. Git-фільтри зберігають байти. Перед публікацією врахувати локальні абсолютні шляхи.

Середовище R5: Windows, .venv-lr3, Python 3.14.5, SQLite 3.50.4, точний збіг усіх 39 залежностей, pip check PASS. HUM-02 виконувався на Python 3.14.10, повна історична звірка залежностей відсутня. HUM-03 виконувався на Linux і SQLite 3.53.1 з Python 3.14.5. HUM-04 виконувався на Windows із Python 3.14.5, частина параметрів походить із персонального звіту. Персональні тривалості зафіксовано як окремі спостереження.

## HUM02-R01–R08

| ID | Поточний стан |
|---|---|
| R01 | Різницю Python задокументовано. Повна історична звірка залежностей очікується. |
| R02 | Актуальний SHA-256 lock — `c5b31b1f597d3e294294a8c659fcffd523e06709b81a2ee8217b4e199ec0064d`. Історичний персональний звіт містить старий хеш. |
| R03 | Спільний collection підтвердив успадковані ID і HUM-02. Історичного персонального collection немає. |
| R04 | Інтегрований Ruff: PASS, All checks passed!. Точний історичний персональний виклик окремо не підтверджено. |
| R05 | Збереження персональних Git blobs підтверджено. Історичного окремого маніфесту логів немає. |
| R06 | Особисте приймання Миколою — PENDING. |
| R07 | Приватність відповіді 409 для TR-0269 — до pre-G6 coverage review. |
| R08 | Зміст пояснення HUM-01 прийнято. Походження окремих формулювань потребує уточнення. |

Персональні логи HUM-04 доступні як текстові копії у звіті. Оригінали та їхні SHA-256 незалежно не перевірено. Спільні прогони є окремими доказами виконання. Особисте приймання реалізованого тесту Марком на точному SHA — PENDING.

## Взаємні пояснення та наступні дії

Давид → HUM-03, Олександр → HUM-04, Марко → HUM-05 та Гліб → HUM-02 — PENDING. Микола → HUM-01: зміст перевірено, уточнення походження формулювань очікується. Незалежне людське рев’ю інтегрованої версії Миколою очікується.

HUM-05 — NOT COMPLETED. G5 OPEN. Остаточний T1 — NOT FROZEN. Після окремого погодження опублікувати докази та відкрити PR lab03/g5-integration → lab03/integration. Провести незалежне рев’ю та завершити персональні внески й пояснення перед командним прийманням. Перед G6 розглянути всі 22 PARTIAL AC-поверхні.

### Оновлення після R5 · 11.12.2026

Давид → HUM-03 — **CROSS-EXPLANATION RECORDED, AI CONTENT REVIEW ACCEPTED**. Шість особистих відповідей збережено дослівно, AI feedback наведено окремо. Інші статуси взаємних пояснень і незалежного рев’ю збережено. G5 OPEN. [Доказ](evidence/team/david-lr3-hum03-cross-explanation.md)
