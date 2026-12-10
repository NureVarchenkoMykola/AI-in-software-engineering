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
