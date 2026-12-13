# LR3-HUM-03 · Відновлення Draft після відхиленого Send

Учасник — Запорожець Олександр. Перевірка — 10.12.2026, локальна гілка lab03/oleksandr-tests.

## Постановка й особистий внесок

У персональному завданні HUM‑03 Олександр визначив, яку поведінку має перевіряти тест.

> Розробити власний тестовий сценарій, який перевіряє поведінку Internship Draft після очищення обов'язкового поля location та відхиленого надсилання на модерацію.

Учасник задав послідовність зі створення повної чернетки, очищення локації, фіксації стану API та SQLite, відхиленого Send, виправлення поля і повторного Send з тим самим ID. Перед реалізацією він підтвердив оракул у робочому діалозі.

> Підтверджую: після 409 INCOMPLETE_DRAFT той самий Draft має location=null. Звірю API й повний рядок SQLite зі знімками після PATCH, включно з updated_at і review_revision=0. В історії має бути лише подія null → Draft.

Учасник погодив реалізацію. Codex провів статичне рев’ю, реалізував погоджений тест і виконав наведені нижче команди. Джерело особистого внеску — постановка й підтвердження Олександра в робочому діалозі.

## Норми та оракул

| Крок | Трасування | Очікування |
| --- | --- | --- |
| Створити повний власний Remote Draft | FR-16, FR-27, AC-07.1, TR-0044, TR-0280, API-15, TX-06 | HTTP 201, Draft, review_revision = 0 та одна подія null → Draft |
| Очистити location і прочитати Draft | FR-16, AC-07.2, LR1-AC-09, TR-0045, API-17, TX-09. Читання — FR-18, AC-07.10, TR-0053, API-16 | HTTP 200, той самий ID і Draft, явний null, решта бізнес-полів та історія збігаються з початковими. Фактичний PATCH оновлює updated_at |
| Надіслати неповний Draft | FR-16, FR-17, AC-07.7, TR-0050, TR-0337 (ERR-INCOMPLETE_DRAFT), API-18 | HTTP 409, code = INCOMPLETE_DRAFT, у field_errors є рівно один запис для location. JSON власника, повний рядок internship і повні рядки історії дорівнюють знімкам після успішного PATCH |
| Відновити location та надіслати той самий Draft | FR-17, FR-27, AC-07.3, TR-0046, TR-0217, API-17/18, I01, TX-06 | PATCH повертає HTTP 200 і Draft. Send повертає HTTP 200 і Pending Review. ID той самий, review_revision = 1, до початкової події додано рівно одну Draft → Pending Review від Company Representative |

Цільовий рядок TR-0370 (DT-15) пов’язує FR-08, FR-16, FR-17, AC-04.1, AC-07.7 та API-08/17/18. TR-0370 задає передумову Remote і валідність решти 11 полів. API-16 дає знімок власної чернетки. API-08 описує загальнодоступні деталі Published/Closed. [Вимоги §6.1.6, §6.2.3, §6.3, §6.4.2 і §6.9.4](../../requirements.md) · [Контракт API-15–18 і §5.2](../../api-contract.md) · [Трасування](../../traceability.csv) · [TX-06 і TX-09](../../architecture.md)

Оракул походить з контракту й очікуваних даних сценарію. Fixture `management` дає ізольовану SQLite в `tmp_path`, локальний `TestClient` і керований час. Початкові дані `FULL` використано з датою `2027-01-01`. Перед першим Send годинник просунуто на секунду, тому зайвий запис `updated_at` можна виявити. `read_transaction` читає повний збережений рядок та історію за `internship_id` в одному знімку. Стан, видимий власнику, перевірено через API-16. Сценарій ізольований від інших тестів і зовнішніх сервісів.

## Базові дані та середовище

| Перевірка | Фактичне значення |
| --- | --- |
| Базовий HEAD | 7e5031eb276454a5a95c26212c1925846ba9ac9b |
| R0 | 26bb87039ccc0529627d6f0fb502fd52b35c148c |
| Дерево app/ у HEAD і R0 | 593c7eb31d8de32b0cc14677112a3d8814f166cb |
| Дерево T0 у R0 | c7d728937eb8cb06abe3ffb03a7c692b6775c654 |
| Дерево T0+AI у HEAD | 619db86d7cdc59057fba674cd742f21b7249ad9d |
| SHA-256 requirements-lr3-lock.txt | c5b31b1f597d3e294294a8c659fcffd523e06709b81a2ee8217b4e199ec0064d |
| Python та інструменти | Python 3.14.5, pytest 9.2.0, pytest-cov 7.1.0, coverage 7.18.0, Bandit 1.9.4, Ruff 0.17.6. Встановлені версії повністю відповідають 39 записам lock |
| SQLite та платформа | SQLite 3.53.1, Linux x86_64. Історичний Windows baseline використовував SQLite 3.50.4 |

Фактичний об’єкт перевірки — робоча копія базового коміту з доданим HUM‑03. Наявний вміст тестового файла збігається з HEAD побайтно до доданої функції, а дерево app/ відповідає R0. Різницю версій SQLite зафіксовано для координатора. Прогони є локальним доказом поведінки HUM‑03, без порівняння метрик з історичним baseline. [Звірка середовища](oleksandr-lr3-hum03/environment.log) · [Історичне середовище](../../lr3-environment.md)

## Виконання

Node ID — `tests/api/test_internships.py::test_incomplete_draft_can_be_corrected_after_rejected_send`.

Фактичні команди виконано з кореня локального репозиторію. Цільову команду виконано двічі.

```sh
/workspace/work/hum03/.venv-lr3/bin/python -B -m pytest -vv -p no:cacheprovider tests/api/test_internships.py::test_incomplete_draft_can_be_corrected_after_rejected_send
/workspace/work/hum03/.venv-lr3/bin/python -B -m pytest -vv -p no:cacheprovider tests/api/test_internships.py
```

| Запуск | Collected / passed | Exit code pytest | Сирий лог |
| --- | --- | --- | --- |
| Цільовий | 1 / 1 | 0 | [pytest-target.log](oleksandr-lr3-hum03/pytest-target.log) |
| Увесь файл tests/api/test_internships.py | 30 / 30 | 0 | [pytest-module.log](oleksandr-lr3-hum03/pytest-module.log) |
| Повторний цільовий | 1 / 1 | 0 | [pytest-target-repeat.log](oleksandr-lr3-hum03/pytest-target-repeat.log) |

У кожному запуску зафіксовано одне StarletteDeprecationWarning щодо httpx у TestClient. Перший виклик інструмента оболонки показав зовнішній exit 1 після завершення, хоча оболонка зберегла безпосередній код pytest 0, а сирий лог показав PASS. Повторний цільовий виклик підтвердив exit 0 і для pytest, і для оболонки. [Коди pytest](oleksandr-lr3-hum03/exit-codes.txt) · [SHA-256](oleksandr-lr3-hum03/SHA256SUMS)

## Межі та взаємне пояснення

Сценарій охоплює індивідуальне очищення location явним null у власному Remote Draft, бізнес-відмову Send та перший успішний перехід I01 після виправлення. Поза його межами — пробільні значення, інші поля, чужі ресурси, рішення модератора, сценарії конкуренції, збої commit та вимірювання покриття або мутацій.

Взаємне пояснення HUM‑04 Максименка Марка — очікується. Олександр має особисто пояснити тест після публікації внеску. Фактичне пояснення від Олександра ще не надане.

## Фінальна регресія й перевірка доказів · 10.12.2026

### Git і успадковані тести

Локальна гілка `lab03/oleksandr-tests` має `HEAD` `7e5031eb276454a5a95c26212c1925846ba9ac9b`. Звірено R0, обидва дерева тестів, дерево `app/`, дерево файлів Skill v1 від коміту `4fd42d5054321bf78ad4a139c9b3d6457a3c3706` і SHA-256 lock. Із 34 відстежуваних шляхів у `tests/` відрізнявся лише `tests/api/test_internships.py` через попереднє додавання HUM‑03. Вихідний префікс файла й успадковані AST-вузли збігаються, включно з fixtures, helpers та assertions. Наявність AI‑01–03 підтверджено у вихідному коді та collection. Єдине доповнення — одна непараметризована функція. `git diff --check` пройшов. [Git-звірка](../../../reports/lr3/team/oleksandr/git-verification.log)

### Середовище, collection і Ruff

Використано `/workspace/work/hum03/.venv-lr3/bin/python`. Python 3.14.5 та всі 39 пакетів збігаються з lock. SQLite 3.53.1 і Linux відрізняються від історичного Windows baseline із SQLite 3.50.4. `python -m pip check` повернув `0` і `No broken requirements found.` Pip 26.1.1 надано через окремий каталог `PYTHONPATH` для цієї команди, тому інструмент не додав пакетів у `.venv-lr3`. Pip попередив про недоступний кеш і виконав перевірку з вимкненим кешем. [Середовище](../../../reports/lr3/team/oleksandr/environment.log) · [Команда pip check](../../../reports/lr3/team/oleksandr/pip-check-command.txt) · [Сирий лог pip check](../../../reports/lr3/team/oleksandr/pip-check.log)

| Перевірка | Команда з інтерпретатором `.venv-lr3` | Результат | Докази |
| --- | --- | --- | --- |
| Повний collection | `python -m pytest --collect-only -q` | 332 унікальні node ID. Pytest 1.53 с, зовнішній час 2.997 с. Коди pytest і оболонки `0` | [Лог](../../../reports/lr3/team/oleksandr/pytest-collect.log) · [Команда й час](../../../reports/lr3/team/oleksandr/pytest-collect.json) |
| Ruff 0.17.6 | `python -m ruff check tests/api/test_internships.py` | `All checks passed!`, exit `0`. Перевірено один файл | [Лог](../../../reports/lr3/team/oleksandr/ruff-target.log) · [Команда й exit codes](../../../reports/lr3/team/oleksandr/ruff-target.json) · [Версія](../../../reports/lr3/team/oleksandr/ruff-version.log) |

Порівняння з оригінальним `pytest-t0-plus-ai-collect.log` зберегло всі 331 успадкований node ID у тому самому відносному порядку. Видалень, перейменувань і дублікатів немає. Дельта містить рівно `tests/api/test_internships.py::test_incomplete_draft_can_be_corrected_after_rejected_send`. Історичний UTF-16 LE BOM/CRLF і поточний UTF-8/LF декодовано лише в пам’яті для порівняння. [Порівняння](../../../reports/lr3/team/oleksandr/collection-comparison.log) · [Базовий лог](../../../reports/lr3/pytest-t0-plus-ai-collect.log)

### Перевірка попередніх доказів та exit codes

Попередні логи засвідчують два цільові проходження 1/1 і модуль 30/30. Усі три зафіксовані коди pytest — `0`. Попередній звіт і стенограма інструмента фіксують зовнішній код першого запуску `1` і повторного `0`. Файл із кодами фіксує завершення pytest, а зовнішній код належить запуску оболонки. Точну причину історичного розходження не встановлено. Копії оригіналів і попередня редакція звіту збережені побайтно у `previous/`. Старий маніфест звірено з архівною редакцією звіту та історичними логами. [Звірка попередніх доказів](../../../reports/lr3/team/oleksandr/previous-verification.log)

### Повна регресія

Фактична команда — `/workspace/work/hum03/.venv-lr3/bin/python -m pytest -q`. Окремий успішний collection зафіксував 332 випадки перед запуском.

| Метрика | Значення |
| --- | --- |
| Collected / passed | 332 / 332 |
| Failed / errors / skipped | 0 / 0 / 0 |
| Warnings | 1, `StarletteDeprecationWarning` щодо `httpx` у `TestClient` |
| Тривалість pytest / зовнішній час | 137.94 с / 150.617 с |
| Exit code pytest / оболонки | `0` / `0` |

Застосунок відповідає дереву R0. Запуск стосується індивідуальної гілки з HUM‑03. [Сирий лог](../../../reports/lr3/team/oleksandr/pytest-regression.log) · [Фактична команда, тривалість і коди](../../../reports/lr3/team/oleksandr/pytest-regression.json)

### Цілісність пакета та особисте приймання

Маніфест охоплює поточні й історичні докази, вихідний файл тесту, lock, використаний базовий лог collection та чинні правила Git для `reports/lr3/`. Інвентар містить розмір, кодування, BOM, EOL, SHA‑256, Git attributes і Git blob ID з фільтрацією та без неї. Маніфест записано у UTF‑8 без BOM з LF. [SHA‑256 manifest](../../../reports/lr3/team/oleksandr/SHA256SUMS) · [Інвентар](../../../reports/lr3/team/oleksandr/inventory.tsv)

Олександр сформулював сценарій, підтвердив оракул відхиленого Send і дозволив реалізацію. AI провів статичне рев’ю, реалізував тест за окремим погодженням і виконав перевірки та збирання доказів. Після регресії й Ruff статус був **BLOCKED** в очікуванні особистого приймання.

10.12.2026 Олександр особисто прийняв сценарій, оракул, реалізований тест і результати. Його повідомлення з робочого діалогу збережено дослівно.

> Приймаю сценарій, оракул, тест і результати HUM‑03 (332/332, Ruff 0). Звіряю Draft після 409 зі знімком після PATCH, щоб виявити побічні зміни. Повторюю Send для того самого ID, щоб підтвердити відновлення саме цієї чернетки.

Після особистого приймання 10.12.2026 HUM‑03 отримав статус **READY FOR COMMIT**.

## Технічне пояснення HUM‑04 · 12.12.2026

**Технічне пояснення підготував Codex.** Автор тесту — Максименко Марко.

Перевірена версія — `7e77ca92bb0396303d376bf01d95d2b0c2a3d398`. Node ID — `tests/api/test_applications.py::test_rejected_profile_patch_does_not_prevent_application_draft_creation`. [Код HUM‑04](https://github.com/NureVarchenkoMykola/AI-in-software-engineering/blob/7e77ca92bb0396303d376bf01d95d2b0c2a3d398/tests/api/test_applications.py#L283)

Передумови — неповний профіль студента, доступне стажування та порожні таблиці заявок і їхньої історії. PATCH через API‑06 з валідним номером телефону повертає `422 PROFILE_INCOMPLETE`, бо обов’язкові ім’я та академічна група залишаються порожніми. Тест порівнює JSON з API‑05 і повний рядок `student_profile` зі знімками до PATCH. Порівняння повного рядка дає змогу виявити частковий запис, зокрема зміну `updated_at`.

Той самий студент створює `Application Draft` через API‑09 та отримує `201`. Це перевіряє незалежність створення валідної заявки від повноти профілю за `TR-0262`. У SQLite очікується рівно одна заявка для цього студента й цього стажування та рівно одна пов’язана подія `null → Draft` із роллю `Student` і часом створення. Фінальна звірка API та SQLite перевіряє, що створення заявки також зберегло початковий стан профілю. [Трасування TR‑0262](https://github.com/NureVarchenkoMykola/AI-in-software-engineering/blob/7e77ca92bb0396303d376bf01d95d2b0c2a3d398/docs/traceability.csv#L263)

## Особисте взаємне пояснення HUM‑04 · 12.12.2026

**Статус — RECORDED.** Нижче дослівні тези Запорожця Олександра з робочого діалогу.

> Мої тези: після 422 звіряю API й SQLite, щоб виявити частковий запис. 201 показує, що неповний профіль не блокує створення чернетки. Одна подія null → Draft для ID заявки підтверджує, що початковий запис не продублювався.
