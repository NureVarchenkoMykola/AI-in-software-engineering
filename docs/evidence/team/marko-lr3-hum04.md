
# LR3-HUM-04 — персональний доказовий звіт

## 1. Загальна інформація

| Параметр | Значення |
|---|---|
| Проєкт | Student Internship Manager |
| Лабораторна робота | ЛР3 |
| Учасник | Максименко Марко |
| Ідентифікатор | LR3-HUM-04 / H-04 |
| Сценарій | Profile Rejection and Subsequent Application Creation |
| Основна прогалина | TR-0262 / PT-13 |
| Дата виконання | 10.12.2026 |
| Робоча гілка | lab03/marko-tests |
| Базова гілка | lab03/integration |
| Технічний результат | PASS |
| Інтеграція | PENDING |
| Незалежне приймання | PENDING |

## 2. Особисте погодження учасника

Учасник підтвердив розуміння та погодження запропонованого сценарію:

> Я ознайомився із запропонованим сценарієм HUM-04,
> розумію зв'язок між операціями Profile PATCH та
> Application Create і погоджую запропоновані
> передумови, дії та oracle.

Окремо учасник погодив реалізацію:

> Погоджую реалізацію LR3-HUM-04 та запропонований
> allowlist із двох файлів. Дозволяю додавання однієї
> нової тестової функції без зміни успадкованих
> тестів та app/.

Створення цього персонального звіту також погоджено
окремим повідомленням учасника.

Формулювання сценарію та реалізація тесту виконувалися
за допомогою ШІ. Особисте погодження не є твердженням
про повністю незалежне від ШІ авторство.

## 3. Ідентифікація baseline

| Артефакт | Контрольне значення |
|---|---|
| Base commit | `7e5031eb276454a5a95c26212c1925846ba9ac9b` |
| R0 commit | `26bb87039ccc0529627d6f0fb502fd52b35c148c` |
| App tree | `593c7eb31d8de32b0cc14677112a3d8814f166cb` |
| Original T0 tree | `c7d728937eb8cb06abe3ffb03a7c692b6775c654` |
| T0+AI tree | `619db86d7cdc59057fba674cd742f21b7249ad9d` |
| Skill v1 commit | `4fd42d5054321bf78ad4a139c9b3d6457a3c3706` |
| Skill v1 tree | `1bd8b780e31c2608e6f502dc4ecee64a08fb3f73` |

Початковий стан робочого дерева був чистим.

Робочу гілку створено безпосередньо від погодженого
базового коміту.

Підтверджено відповідність дерев app/, T0, T0+AI
та Skill v1 контрольним значенням.

Перевірка diff Skill v1 завершилася з exit code 0.

Зміни успадкованих тестів, коду застосунку та
нормативних артефактів не виконувалися.

## 4. Перевірка lock-файлу

Файл: `requirements-lr3-lock.txt`.

Еталонний SHA-256:

`c5b31b1f597d3e294294a8c659fcffd523e06709b81a2ee8217b4e199ec0064d`

Фактичний SHA-256 локального файлу Windows:

`8251f0eeeb522d1bbd3f25a4087ddb3727b290ae9763cbff0ab3671f413e9294`

SHA-256 після нормалізації CRLF до LF:

`c5b31b1f597d3e294294a8c659fcffd523e06709b81a2ee8217b4e199ec0064d`

SHA-256 Git blob:

`c5b31b1f597d3e294294a8c659fcffd523e06709b81a2ee8217b4e199ec0064d`

Додаткові результати:

- core.autocrlf = true;
- Git index: LF;
- working tree: CRLF;
- кількість CRLF: 39;
- git diff для lock-файлу: порожній.

Розбіжність побайтової контрольної суми локального
файлу пояснюється перетворенням кінців рядків Windows.

Після нормалізації контрольна сума повністю відповідає
еталону. Lock-файл та конфігурація Git не змінювалися.

## 5. Фактичне середовище

| Компонент | Очікуване | Фактичне | Рішення |
|---|---|---|---|
| ОС | Windows | Windows AMD64 | Зафіксовано |
| Python | 3.14.5 | 3.14.5 | MATCH |
| SQLite | 3.50.4 | 3.50.4 | MATCH |
| pytest | 9.2.0 | 9.2.0 | MATCH |
| pytest-cov | 7.1.0 | 7.1.0 | MATCH |
| coverage | 7.18.0 | 7.18.0 | MATCH |
| Bandit | 1.9.4 | 1.9.4 | MATCH |
| Ruff | 0.17.6 | 0.17.6 | MATCH |

Початково на робочому комп'ютері був Python 3.14.10.

Для відповідності погодженому середовищу окремо
встановлено Python 3.14.5 через Python Install Manager.

Попередні версії Python не видалялися.

Створено окреме віртуальне середовище поза репозиторієм:

`%LOCALAPPDATA%\Temp\sim-marko-lr3-hum04\venv`

Залежності встановлено командою:

```powershell
& $python -m pip install -r requirements-lr3-lock.txt
```

Результат: exit code 0.

Перевірка:

```powershell
& $python -m pip check
```

Фактичний результат:

```text
No broken requirements found.
```

Попередження кешу pip не перешкодили встановленню.
Оновлення pip або зміна зафіксованих залежностей
не виконувалися.

## 6. Нормативні джерела та oracle

Oracle сформовано на основі вимог і контракту,
а не шляхом копіювання фактичної поведінки застосунку.

Джерела на базовому коміті:

- [requirements.md](../../requirements.md)
- [api-contract.md](../../api-contract.md)
- [architecture.md](../../architecture.md)
- [traceability.csv](../../traceability.csv)
- [lr3-test-gap-analysis.md](../../lr3-test-gap-analysis.md)
- [lr3-experiment-plan.md](../../lr3-experiment-plan.md)
- [lr3-team-plan.md](../../lr3-team-plan.md)

Основне нормативне рішення — LR1-D-47.

Початковий Student Profile може містити незаповнені
full_name та academic_group.

Під час Profile PATCH перевіряється результуючий
профіль. Обидва обов'язкові поля повинні бути заповнені.

Водночас повнота Profile не є додатковим guard
для створення Application.

PT-13 прямо визначає послідовність:

1. Початковий неповний Student Profile.
2. PATCH лише номера телефону.
3. Відмова HTTP 422.
4. Незалежне створення допустимої Application.

API-09 дозволяє створення Application за виконання
власних бізнес-передумов, незалежно від повноти Profile.

LR1-D-48 визначає канонічний reference і серверний
UTC-час.

### 6.1. Трасування

| Норма | Перевірена поверхня |
|---|---|
| TR-0262 / PT-13 | Основний комбінований сценарій |
| FR-05 | Власний Student Profile |
| FR-10 | Створення Application |
| FR-27 | Початкова історія статусів |
| AC-01.2 | Відмова PATCH неповного Profile |
| AC-05.1 | Допустиме створення Draft |
| AC-05.2 | Серверна ідентичність та submitted_at |
| LR1-AC-14 | Відсутність часткових змін |
| LR1-D-47 | Відсутність додаткового Profile guard |
| LR1-D-48 | Reference та UTC timestamps |
| TR-0007 | Відхилення неповного Profile |
| TR-0028 | Створення Application та initial history |
| TR-0029 | Частина щодо серверної ідентичності та Draft |
| TX-09 | Межа транзакції Profile PATCH |
| TX-03 | Application та initial history |

FR-09, FR-11 та FR-20 враховано при формуванні
допустимих передумов Create Application.

AC-01.3 / TR-0008 мають лише суміжну релевантність:
позитивне збереження контакту не перевіряється.

TR-0024 належить до API-08. Його самостійне покриття
цим сценарієм не заявляється.

TR-0262 у baseline має результат PARTIAL.
Новий тест надає додатковий доказ щодо комбінованої
межі Profile PATCH / Application Create.

Формальне оновлення спільної traceability.csv
залишається відповідальністю координатора.

## 7. Аналіз дублювання T0 та AI-01

Наявний T0-тест:

`tests/api/test_applications.py::test_creation_returns_generated_reference_and_one_initial_event[Draft]`

Перевіряє створення Draft, reference та initial history,
зокрема за початкового неповного профілю.

Наявний AI-01:

`tests/api/test_profile.py::test_rejected_phone_only_patch_preserves_initial_profile`

Перевіряє відмову Profile PATCH із PROFILE_INCOMPLETE
та незмінність профілю після відмови.

Проте ці тести окремо не перевіряють послідовність:

Rejected Profile PATCH -> Create Application ->
повторне читання Profile та порівняння стану БД.

HUM-04 доповнює наявні докази комбінованим
cross-workflow сценарієм.

Успадковані тести та їхні oracle залишено незмінними.

## 8. Передумови тесту

- Ізольована SQLite-БД через tmp_path.
- Зареєстрований синтетичний Student.
- Зареєстрований Company Representative.
- Початковий неповний Student Profile.
- Internship у статусі Published.
- Дедлайн Internship: 2026-07-02.
- Відсутність блокуючої Application.
- Відсутність записів application_status_history.
- Керований UTC Clock.
- Відсутність зовнішніх сервісів.

Для підготовки Published Internship використано
успадкований helper internship(), який встановлює
статус у тестовій SQLite-БД.

Це підготовка fixture, а не доказ правильності
процесу модерації.

## 9. Сценарій та очікуваний результат

| Крок | Дія | Oracle |
|---|---|---|
| 1 | GET own Profile | HTTP 200 |
| 2 | Знімок Student Profile у БД | Початковий стан P0 |
| 3 | Перевірка Application/history | 0 записів |
| 4 | PATCH лише phone_number | HTTP 422 |
| 5 | Перевірка error code | PROFILE_INCOMPLETE |
| 6 | GET Profile після відмови | Повна рівність з P0 |
| 7 | Знімок Profile після відмови | Повна рівність з P0 |
| 8 | Перевірка Application/history | 0 записів |
| 9 | POST Create Application Draft | HTTP 201 |
| 10 | Перевірка Application | Рівно один запис |
| 11 | Перевірка initial history | Рівно один запис |
| 12 | GET Profile після Create | Повна рівність з P0 |
| 13 | Фінальний знімок Profile | Повна рівність з P0 |

PATCH payload:

```json
{
  "phone_number": "+380501234567"
}
```

Create Application payload:

```json
{
  "initial_status": "Draft"
}
```

Додатково перевіряються:

- відповідність student_id зареєстрованому Student;
- відповідність internship_id підготовленій практиці;
- канонічний APP-reference;
- application_status = Draft;
- submitted_at = null;
- created_at та updated_at Application;
- previous_status = null;
- new_status = Draft;
- initiator_role = Student;
- application_id initial history;
- changed_at відповідно до керованого UTC Clock.

Керований час збільшується перед PATCH та Create.
Це дає змогу виявити небажану зміну updated_at
профілю під час кожної операції.

## 10. Реалізація

Файл:

`tests/api/test_applications.py`

Node ID:

`tests/api/test_applications.py::test_rejected_profile_patch_does_not_prevent_application_draft_creation`

Використані успадковані fixture та helpers:

- application_app;
- internship();
- apply();
- stored();
- read_transaction().

Додано одну тестову функцію.

Статистика diff до створення звіту:

```text
tests/api/test_applications.py | 121 insertions
1 file changed, 121 insertions(+)
```

Видалених рядків: 0.

Нові залежності, fixtures та зміни app/ відсутні.

## 11. Allowlist та Safety Review

Погоджений allowlist:

1. tests/api/test_applications.py
2. docs/evidence/team/marko-lr3-hum04.md

| Критерій | Рішення |
|---|---|
| Одна нова тестова функція | PASS |
| Успадковані тести незмінні | PASS |
| AI-01–03 незмінні | PASS |
| app/ незмінний | PASS |
| Skill v1 незмінний | PASS |
| Lock-файл незмінний | PASS |
| Ізольовані fixtures | PASS |
| Детермінований час | PASS |
| Незалежні read-only DB snapshots | PASS |
| Відсутність зовнішніх сервісів | PASS |
| Відсутність нових залежностей | PASS |
| git diff --check | PASS |

Рев'ю виконано за допомогою ШІ на основі фактичного
diff до запуску pytest.

Незалежне людське приймання точного SHA ще не виконано.

## 12. Результати виконання

### 12.1. Цільова collection

Команда:

```powershell
& $python -m pytest --collect-only -q $node
```

Фактичний результат:

```text
1 test collected in 0.61s
```

Exit code: 0.

### 12.2. Цільовий pytest

Команда:

```powershell
& $python -m pytest -vv $node
```

Фактичний результат:

```text
1 passed, 1 warning in 0.80s
```

Exit code: 0.

Рішення: PASS.

Усі assertions щодо відмови Profile PATCH,
створення Draft, initial history та незмінності
Profile успішно виконано.

### 12.3. Повна collection

Команда:

```powershell
& $python -m pytest --collect-only -q
```

Фактичний результат:

```text
332 tests collected in 0.82s
```

Exit code: 0.

### 12.4. Незалежна collection baseline

Baseline отримано через git archive точного
базового коміту.

```powershell
git archive --format=zip --output="$lr3\baseline-t0-ai.zip" 7e5031eb276454a5a95c26212c1925846ba9ac9b
Expand-Archive -Path "$lr3\baseline-t0-ai.zip" -DestinationPath $baseline
```

У розпакованій копії виконано collection з тим самим
Python та набором залежностей.

Фактичний результат:

```text
331 tests collected in 1.16s
```

Exit code: 0.

### 12.5. Порівняння node IDs

| Набір | Кількість |
|---|---:|
| Original T0 | 328 |
| Baseline T0+AI | 331 |
| Локальний T0+AI+HUM-04 | 332 |
| Додано node IDs | 1 |
| Видалено node IDs | 0 |

Фактичний результат Compare-Object:

```text
Baseline nodes: 331
Current nodes: 332

InputObject   : tests/api/test_applications.py::test_rejected_profile_patch_does_not_prevent_application_draft_creation
SideIndicator : =>
```

Рішення: PASS.

Відсутні node IDs з позначенням <=.

Локальний набір із 332 тестів не є замороженим
командним T1.

### 12.6. Повна регресія

Команда:

```powershell
& $python -m pytest -q
```

Перший фактичний запуск:

```text
332 passed, 1 warning in 116.13s (0:01:56)
```

Другий фактичний запуск:

```text
332 passed, 1 warning in 117.85s (0:01:57)
```

Exit code другого запуску: 0.

Exit code першого запуску окремо не збережено.

Під час повторного запуску файл
hum04-full-pytest.txt був перезаписаний.

Перший результат збережено у переданому учасником
термінальному transcript. Контрольна сума
hum04-full-pytest.txt відповідає другому запуску.

Рішення: PASS.

### 12.7. Ruff

Команда:

```powershell
& $python -m ruff check tests/api/test_applications.py
```

Результат:

```text
All checks passed!
```

Exit code: 0.

Перевірка обмежена файлом внеску HUM-04.
Результат не є глобальним аудитом Ruff або Bandit.

## 13. Попередження

Під час collection і pytest отримано попередження:

```text
StarletteDeprecationWarning: Using `httpx` with
`starlette.testclient` is deprecated;
install `httpx2` instead.
```

Попередження не призвело до падіння тестів.

Заміна httpx на httpx2 не виконувалася, оскільки
це виходить за межі allowlist та погодженого
lock-файлу.

Попередження не приховувалося.

## 14. Доказові артефакти та SHA-256

Сирі логи збережено поза репозиторієм:

`%LOCALAPPDATA%\Temp\sim-marko-lr3-hum04\evidence`

| Файл | SHA-256 |
|---|---|
| baseline-collection.txt | `09C225C90AB570DD5C3848E653766ECC4CD7E959EF5976EBFC40334D9B36C174` |
| hum04-collection.txt | `EE4A1763D4F2B83FC328F15D34CA35EF3214B5EEEAF5F5F195D0D115B001AD72` |
| hum04-full-collection.txt | `064B574821F84DD8C9D865F4A79FF4A712D64517BD9387F93F057670946229CD` |
| hum04-full-pytest.txt | `6D10DCF4E88CBA3114E89CE307D5D4C2946418C15F9BB6ED7CB8B69A7005C4E5` |
| hum04-ruff.txt | `AF352A86840AD0AF3D37EA0D9197F868363A6DAC6B1C2EF5D2722F6B41D2D9AF` |
| hum04-targeted.txt | `44261F3D542FAA8B52CF29808CA647A855BA6259B1FE2252076A9F06A8FBE45E` |
| node-comparison.txt | `55CE0575127B091B76E01C172CF39D9615C80C351D9DCF5C83101A591207A28A` |

Контрольні суми обчислено командою:

```powershell
Get-ChildItem "$evidence\*.txt" |
    Get-FileHash -Algorithm SHA256 |
    Format-List
```

SHA-256 належать оригінальним локальним файлам,
а не їх текстовому відображенню у Markdown.

## 15. Фінальна перевірка baseline

Команди:

```powershell
git branch --show-current
git rev-parse HEAD
git rev-parse HEAD:app
git status --short --untracked-files=all
git diff --stat
git diff --name-status HEAD
git diff --exit-code HEAD -- app/
git diff --exit-code HEAD -- .agents/skills/internship-slice requirements-lr3-lock.txt
git diff --check
```

Фактичні результати до створення звіту:

- Branch: lab03/marko-tests.
- HEAD: 7e5031eb276454a5a95c26212c1925846ba9ac9b.
- App tree: 593c7eb31d8de32b0cc14677112a3d8814f166cb.
- Змінений файл: tests/api/test_applications.py.
- Додано 121 рядок.
- Видалено 0 рядків.
- Diff app/: exit code 0.
- Diff Skill v1 та lock: exit code 0.
- git diff --check: exit code 0.

R0 не змінено.

Commit, push та merge на момент цієї перевірки
не виконувалися.

## 16. Особистий внесок та використання ШІ

Фактично виконані учасником дії:

- погодження сценарію та oracle;
- погодження allowlist;
- створення персональної робочої гілки;
- перевірка SHA та Git trees;
- перевірка контрольної суми lock-файлу;
- встановлення Python 3.14.5;
- створення ізольованого середовища;
- встановлення та перевірка залежностей;
- внесення погодженого тестового коду до файлу;
- запуск Git-перевірок;
- запуск цільового pytest;
- виконання повної collection;
- порівняння node IDs;
- два запуски повної регресії;
- запуск Ruff;
- збереження логів та контрольних сум;
- погодження створення персонального звіту.

ШІ використовувався для статичного аналізу,
формулювання запропонованого сценарію, розробки
тестового коду, попереднього safety review,
підготовки команд і проєкту цього звіту.

Фактичні команди виконувалися учасником локально.

Фактичні результати отримано з наданого учасником
термінального виводу, а не шляхом моделювання.

Незалежне від ШІ авторство не заявляється.

## 17. Пояснення чужого тесту HUM-05

Автор: Тимбота Гліб.

Запланований сценарій: TR-0246, перевірка граничних
календарних дат та дедлайнів.

Статус особистого пояснення: PENDING.

Для завершення цього пункту необхідно отримати
фактичний опублікований тест HUM-05, його точний SHA
та node IDs, після чого учасник повинен особисто
пояснити нормативний oracle, передумови і причину
кожного ключового assertion.

Неіснуючий або неперевірений результат пояснення
не заявляється.

## 18. Межі та обмеження

HUM-04 перевіряє одну конкретну комбіновану
послідовність API-05, API-06 та API-09.

Тест не доводить:

- повне покриття всіх варіантів Profile PATCH;
- повне покриття всіх Application guards;
- правильність процесу модерації Internship;
- усі сценарії Submit Application;
- відсутність будь-яких дефектів системи;
- глобальну безпеку застосунку;
- mutation score;
- line або branch coverage фінального T1.

Формальне погодження викладачем не підтверджено.

Окреме незалежне рев'ю внеску на точному SHA
ще не проведено.

Мутації, M3 fix та командний freeze T1 не виконувалися.

Спільні документи, ai-log.md, traceability.csv
та lr3-team-plan.md не змінювалися.

Закриття командних gates не заявляється.

## 19. Підсумкове рішення

| Критерій | Результат |
|---|---|
| Нормативний oracle | PASS |
| Цільовий HUM-04 | PASS |
| Collection | 332/332 |
| Збереження baseline node IDs | PASS |
| Повна регресія | 332/332 PASS |
| Повторна регресія | 332/332 PASS |
| Ruff для файлу внеску | PASS |
| Allowlist | PASS |
| Незмінність R0 | PASS |
| Доказові логи | 7 файлів |
| Особисте пояснення HUM-05 | PENDING |
| Незалежне приймання | PENDING |
| Інтеграція | PENDING |
| G5–G10 | OPEN |

Технічна частина LR3-HUM-04 успішно виконана.

Новий сценарій додає доказ незалежності створення
допустимої Draft Application від попередньої
відхиленої операції Profile PATCH.

Внесок потребує завершення персонального пояснення
HUM-05, перевірки доказового комплекту та окремого
рішення координатора щодо інтеграції.

## 20. Додаток: фактичні логи виконання


### hum04-collection.txt

SHA-256 оригінального файлу: EE4A1763D4F2B83FC328F15D34CA35EF3214B5EEEAF5F5F195D0D115B001AD72

<details>
<summary>Повний лог виконання</summary>

```text
tests/api/test_applications.py::test_rejected_profile_patch_does_not_prevent_application_draft_creation

============================== warnings summary ===============================
..\AppData\Local\Temp\sim-marko-lr3-hum04\venv\Lib\site-packages\fastapi\testclient.py:1
  C:\Users\drmak\AppData\Local\Temp\sim-marko-lr3-hum04\venv\Lib\site-packages\fastapi\testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
    from starlette.testclient import TestClient as TestClient  # noqa

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
1 test collected in 0.61s

```

</details>


### hum04-targeted.txt

SHA-256 оригінального файлу: 44261F3D542FAA8B52CF29808CA647A855BA6259B1FE2252076A9F06A8FBE45E

<details>
<summary>Повний лог виконання</summary>

```text
============================= test session starts =============================
platform win32 -- Python 3.14.5, pytest-9.2.0, pluggy-1.7.0 -- C:\Users\drmak\AppData\Local\Temp\sim-marko-lr3-hum04\venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\drmak\AI-in-software-engineering
configfile: pyproject.toml
plugins: anyio-4.16.0, cov-7.1.0
collecting ... collected 1 item

tests/api/test_applications.py::test_rejected_profile_patch_does_not_prevent_application_draft_creation PASSED [100%]

============================== warnings summary ===============================
..\AppData\Local\Temp\sim-marko-lr3-hum04\venv\Lib\site-packages\fastapi\testclient.py:1
  C:\Users\drmak\AppData\Local\Temp\sim-marko-lr3-hum04\venv\Lib\site-packages\fastapi\testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
    from starlette.testclient import TestClient as TestClient  # noqa

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
======================== 1 passed, 1 warning in 0.80s =========================

```

</details>


### hum04-full-collection.txt

SHA-256 оригінального файлу: 064B574821F84DD8C9D865F4A79FF4A712D64517BD9387F93F057670946229CD

<details>
<summary>Повний лог виконання</summary>

```text
tests/api/test_a01_review_regressions.py::test_internship_service_return_annotations[list_company_internships]
tests/api/test_a01_review_regressions.py::test_internship_service_return_annotations[moderation_queue]
tests/api/test_a01_review_regressions.py::test_internship_service_return_annotations[catalogue]
tests/api/test_a01_review_regressions.py::test_api_modules_import_and_openapi_matches_ai_draft
tests/api/test_a01_review_regressions.py::test_application_creation_rejects_invalid_id[0]
tests/api/test_a01_review_regressions.py::test_application_creation_rejects_invalid_id[-1]
tests/api/test_a01_review_regressions.py::test_application_creation_rejects_invalid_id[9223372036854775808]
tests/api/test_a01_review_regressions.py::test_application_creation_rejects_invalid_id[\uff11\uff12]
tests/api/test_a01_review_regressions.py::test_application_command_preserves_lookup_validation_and_conflict_priority
tests/api/test_application_resume.py::test_resume_preserves_draft_and_returns_eligibility[False-False-None]
tests/api/test_application_resume.py::test_resume_preserves_draft_and_returns_eligibility[False-True-DEADLINE_EXPIRED]
tests/api/test_application_resume.py::test_resume_preserves_draft_and_returns_eligibility[True-True-CLOSED]
tests/api/test_application_resume.py::test_resume_checks_access_then_query_and_state
tests/api/test_application_resume.py::test_resume_openapi_declares_view_history_and_response
tests/api/test_application_save.py::test_save_draft_is_a_repeatable_no_op[False-False]
tests/api/test_application_save.py::test_save_draft_is_a_repeatable_no_op[False-True]
tests/api/test_application_save.py::test_save_draft_is_a_repeatable_no_op[True-True]
tests/api/test_application_save.py::test_save_draft_rejects_foreign_body_query_and_non_draft
tests/api/test_application_save.py::test_save_draft_openapi_has_no_body_or_query
tests/api/test_application_status.py::test_submit_preserves_reference_and_records_timestamp_once
tests/api/test_application_status.py::test_owned_draft_cannot_transition_to_accepted
tests/api/test_application_status.py::test_access_validation_and_state_priority
tests/api/test_application_status.py::test_committed_close_and_submit_order[False]
tests/api/test_application_status.py::test_committed_close_and_submit_order[True]
tests/api/test_application_status.py::test_submit_after_kyiv_deadline_leaves_draft_unchanged
tests/api/test_application_status.py::test_concurrent_close_and_submit_preserve_committed_order
tests/api/test_application_status.py::test_submit_excludes_own_draft_and_applies_pair_guard[Accepted-APPLY_ACCEPTED]
tests/api/test_application_status.py::test_submit_excludes_own_draft_and_applies_pair_guard[Submitted-APPLY_ACTIVE]
tests/api/test_application_status.py::test_session_revocation_between_preflight_and_write
tests/api/test_application_status.py::test_concurrent_submit_commits_once
tests/api/test_application_status.py::test_history_failure_rolls_back_submit
tests/api/test_application_status.py::test_unknown_commit_does_not_repeat_submit
tests/api/test_application_withdraw.py::test_withdraw_preserves_identity_and_submitted_at_after_expiry[False-Submitted]
tests/api/test_application_withdraw.py::test_withdraw_preserves_identity_and_submitted_at_after_expiry[False-Under Review]
tests/api/test_application_withdraw.py::test_withdraw_preserves_identity_and_submitted_at_after_expiry[False-Interview]
tests/api/test_application_withdraw.py::test_withdraw_preserves_identity_and_submitted_at_after_expiry[True-Submitted]
tests/api/test_application_withdraw.py::test_withdraw_preserves_identity_and_submitted_at_after_expiry[True-Under Review]
tests/api/test_application_withdraw.py::test_withdraw_preserves_identity_and_submitted_at_after_expiry[True-Interview]
tests/api/test_application_withdraw.py::test_withdraw_rejects_terminal_state[Accepted]
tests/api/test_application_withdraw.py::test_withdraw_rejects_terminal_state[Rejected]
tests/api/test_application_withdraw.py::test_withdraw_rejects_terminal_state[Withdrawn]
tests/api/test_application_withdraw.py::test_concurrent_withdraw_commits_one_event
tests/api/test_application_withdraw.py::test_withdraw_history_failure_rolls_back_status
tests/api/test_application_withdraw.py::test_withdraw_requires_owned_application_and_current_state
tests/api/test_applications.py::test_creation_returns_generated_reference_and_one_initial_event[Draft]
tests/api/test_applications.py::test_creation_returns_generated_reference_and_one_initial_event[Submitted]
tests/api/test_applications.py::test_deadline_and_state_precedence
tests/api/test_applications.py::test_existing_application_status_controls_reapply[Accepted]
tests/api/test_applications.py::test_existing_application_status_controls_reapply[Rejected]
tests/api/test_applications.py::test_existing_application_status_controls_reapply[Withdrawn]
tests/api/test_applications.py::test_role_visibility_and_strict_input
tests/api/test_applications.py::test_session_is_rechecked_in_write_transaction
tests/api/test_applications.py::test_simultaneous_draft_and_submitted_are_one_blocking_pair
tests/api/test_applications.py::test_initial_history_error_rolls_back_whole_creation
tests/api/test_applications.py::test_close_race_preserves_committed_application_or_blocks_creation
tests/api/test_applications.py::test_unknown_commit_does_not_repeat_application_creation
tests/api/test_applications.py::test_rejected_profile_patch_does_not_prevent_application_draft_creation
tests/api/test_auth.py::test_student_signup_stores_only_hash_and_digest
tests/api/test_auth.py::test_company_signup_links_owner_and_allows_equal_company_names
tests/api/test_auth.py::test_duplicate_is_global_across_roles_after_normalization
tests/api/test_auth.py::test_public_signup_rejects_staff[Moderator]
tests/api/test_auth.py::test_public_signup_rejects_staff[System Administrator]
tests/api/test_auth.py::test_password_limits_are_unicode_code_points[14-422]
tests/api/test_auth.py::test_password_limits_are_unicode_code_points[15-201]
tests/api/test_auth.py::test_password_limits_are_unicode_code_points[128-201]
tests/api/test_auth.py::test_password_limits_are_unicode_code_points[129-422]
tests/api/test_auth.py::test_signup_rejects_invalid_fields_without_echoing_input[payload0]
tests/api/test_auth.py::test_signup_rejects_invalid_fields_without_echoing_input[payload1]
tests/api/test_auth.py::test_signup_rejects_invalid_fields_without_echoing_input[payload2]
tests/api/test_auth.py::test_signup_rejects_invalid_fields_without_echoing_input[payload3]
tests/api/test_auth.py::test_signup_rejects_invalid_fields_without_echoing_input[payload4]
tests/api/test_auth.py::test_signup_rejects_invalid_fields_without_echoing_input[payload5]
tests/api/test_auth.py::test_signup_rejects_invalid_fields_without_echoing_input[payload6]
tests/api/test_auth.py::test_signup_rolls_back_if_dependent_write_fails[payload0-trigger0]
tests/api/test_auth.py::test_signup_rolls_back_if_dependent_write_fails[payload1-trigger1]
tests/api/test_auth.py::test_signup_rolls_back_if_dependent_write_fails[payload2-trigger2]
tests/api/test_auth.py::test_signup_rolls_back_if_dependent_write_fails[payload3-trigger3]
tests/api/test_auth.py::test_concurrent_signup_with_same_normalized_email
tests/api/test_auth.py::test_unknown_commit_returns_no_token_and_does_not_repeat
tests/api/test_auth.py::test_signup_clock_failure_rolls_back
tests/api/test_auth.py::test_openapi_documents_both_public_signup_variants
tests/api/test_auth.py::test_signup_transport_errors[{"role":"Student","role":"Student"}-application/json-400-MALFORMED_JSON]
tests/api/test_auth.py::test_signup_transport_errors[{"email":NaN}-application/json-400-MALFORMED_JSON]
tests/api/test_auth.py::test_signup_transport_errors[{-application/json-400-MALFORMED_JSON]
tests/api/test_auth.py::test_signup_transport_errors[{}-text/plain-415-UNSUPPORTED_MEDIA_TYPE]
tests/api/test_auth.py::test_signup_transport_errors[body4-application/json-413-PAYLOAD_TOO_LARGE]
tests/api/test_auth.py::test_login_logout_and_independent_sessions
tests/api/test_auth.py::test_login_unknown_and_wrong_password_are_indistinguishable
tests/api/test_auth.py::test_logout_rejects_missing_invalid_and_unknown_bearer[None]
tests/api/test_auth.py::test_logout_rejects_missing_invalid_and_unknown_bearer[Basic YQ==]
tests/api/test_auth.py::test_logout_rejects_missing_invalid_and_unknown_bearer[Bearer invalid]
tests/api/test_auth.py::test_logout_rejects_missing_invalid_and_unknown_bearer[Bearer AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA]
tests/api/test_auth.py::test_login_session_insert_failure_and_concurrent_logout
tests/api/test_candidate_status.py::test_company_transitions_stay_valid_after_closure_and_expiry[Published-Submitted-Under Review]
tests/api/test_candidate_status.py::test_company_transitions_stay_valid_after_closure_and_expiry[Published-Under Review-Interview]
tests/api/test_candidate_status.py::test_company_transitions_stay_valid_after_closure_and_expiry[Published-Under Review-Rejected]
tests/api/test_candidate_status.py::test_company_transitions_stay_valid_after_closure_and_expiry[Published-Interview-Accepted]
tests/api/test_candidate_status.py::test_company_transitions_stay_valid_after_closure_and_expiry[Published-Interview-Rejected]
tests/api/test_candidate_status.py::test_company_transitions_stay_valid_after_closure_and_expiry[Closed-Submitted-Under Review]
tests/api/test_candidate_status.py::test_company_transitions_stay_valid_after_closure_and_expiry[Closed-Under Review-Interview]
tests/api/test_candidate_status.py::test_company_transitions_stay_valid_after_closure_and_expiry[Closed-Under Review-Rejected]
tests/api/test_candidate_status.py::test_company_transitions_stay_valid_after_closure_and_expiry[Closed-Interview-Accepted]
tests/api/test_candidate_status.py::test_company_transitions_stay_valid_after_closure_and_expiry[Closed-Interview-Rejected]
tests/api/test_candidate_status.py::test_forbidden_company_command_is_read_only[Withdrawn-Accepted]
tests/api/test_candidate_status.py::test_forbidden_company_command_is_read_only[Accepted-Rejected]
tests/api/test_candidate_status.py::test_forbidden_company_command_is_read_only[Rejected-Interview]
tests/api/test_candidate_status.py::test_forbidden_company_command_is_read_only[Submitted-Accepted]
tests/api/test_candidate_status.py::test_forbidden_company_command_is_read_only[Under Review-Under Review]
tests/api/test_candidate_status.py::test_forbidden_company_command_is_read_only[Interview-Draft]
tests/api/test_candidate_status.py::test_reject_with_stale_under_review_expectation_preserves_interview
tests/api/test_candidate_status.py::test_candidate_command_checks_scope_before_business_input
tests/api/test_candidate_status.py::test_accept_rolls_back_if_history_or_notification_insert_fails[application_status_history]
tests/api/test_candidate_status.py::test_accept_rolls_back_if_history_or_notification_insert_fails[accepted_notification]
tests/api/test_candidate_status.py::test_accept_does_not_replay_after_unknown_commit
tests/api/test_candidate_status.py::test_candidate_command_openapi_matches_contract
tests/api/test_candidates.py::test_candidate_visibility_exact_projection_and_order
tests/api/test_candidates.py::test_candidate_profile_is_live_and_withdrawn_only_has_empty_main
tests/api/test_candidates.py::test_candidate_access_and_error_precedence
tests/api/test_candidates.py::test_owned_internship_status_does_not_limit_reading_candidates[Draft]
tests/api/test_candidates.py::test_owned_internship_status_does_not_limit_reading_candidates[Pending Review]
tests/api/test_candidates.py::test_owned_internship_status_does_not_limit_reading_candidates[Rejected]
tests/api/test_candidates.py::test_owned_internship_status_does_not_limit_reading_candidates[Closed]
tests/api/test_candidates.py::test_candidate_read_keeps_one_snapshot
tests/api/test_candidates.py::test_candidate_openapi_matches_contract
tests/api/test_catalogue.py::test_catalogue_status_projection_role_and_order
tests/api/test_catalogue.py::test_deadline_is_inclusive_until_kyiv_midnight
tests/api/test_catalogue.py::test_apply_reason_precedence_with_persisted_applications
tests/api/test_catalogue.py::test_close_removes_catalogue_card_but_keeps_direct_details
tests/api/test_catalogue.py::test_search_uses_unicode_substrings_only_in_contract_fields
tests/api/test_catalogue.py::test_all_filters_intersect_and_reset_keeps_catalogue_order
tests/api/test_catalogue.py::test_catalogue_rejects_invalid_and_repeated_query_parameters
tests/api/test_catalogue.py::test_direction_filter_alone_matches_only_normalized_exact_value
tests/api/test_final_guards.py::test_all_protected_routes_role_matrix
tests/api/test_final_guards.py::test_lock_error_is_sanitized_and_distinct_from_business_conflict
tests/api/test_final_guards.py::test_clock_regression_fails_closed_for_real_core_read_and_write
tests/api/test_final_recovery.py::test_rec_sg_signup_recovers_with_explicit_login[confirmed]
tests/api/test_final_recovery.py::test_rec_sg_signup_recovers_with_explicit_login[unknown]
tests/api/test_final_recovery.py::test_rec_sg_signup_recovers_with_explicit_login[response-loss]
tests/api/test_final_recovery.py::test_rec_li_only_explicit_new_login_issues_a_token[confirmed]
tests/api/test_final_recovery.py::test_rec_li_only_explicit_new_login_issues_a_token[unknown]
tests/api/test_final_recovery.py::test_rec_li_only_explicit_new_login_issues_a_token[response-loss]
tests/api/test_final_recovery.py::test_rec_lo_checks_revocation_without_reusing_token[confirmed]
tests/api/test_final_recovery.py::test_rec_lo_checks_revocation_without_reusing_token[unknown]
tests/api/test_final_recovery.py::test_rec_lo_checks_revocation_without_reusing_token[response-loss]
tests/api/test_final_recovery.py::test_rec_ca_recovers_from_own_application_list_and_history[confirmed]
tests/api/test_final_recovery.py::test_rec_ca_recovers_from_own_application_list_and_history[unknown]
tests/api/test_final_recovery.py::test_rec_ca_recovers_from_own_application_list_and_history[response-loss]
tests/api/test_final_recovery.py::test_rec_tr_reads_scoped_transition_result[confirmed-student]
tests/api/test_final_recovery.py::test_rec_tr_reads_scoped_transition_result[confirmed-company]
tests/api/test_final_recovery.py::test_rec_tr_reads_scoped_transition_result[unknown-student]
tests/api/test_final_recovery.py::test_rec_tr_reads_scoped_transition_result[unknown-company]
tests/api/test_final_recovery.py::test_rec_tr_reads_scoped_transition_result[response-loss-student]
tests/api/test_final_recovery.py::test_rec_tr_reads_scoped_transition_result[response-loss-company]
tests/api/test_final_recovery.py::test_rec_ci_reads_own_list_then_details[confirmed]
tests/api/test_final_recovery.py::test_rec_ci_reads_own_list_then_details[unknown]
tests/api/test_final_recovery.py::test_rec_ci_reads_own_list_then_details[response-loss]
tests/api/test_final_recovery.py::test_rec_it_reads_current_state_without_private_access[confirmed-company]
tests/api/test_final_recovery.py::test_rec_it_reads_current_state_without_private_access[confirmed-moderator]
tests/api/test_final_recovery.py::test_rec_it_reads_current_state_without_private_access[unknown-company]
tests/api/test_final_recovery.py::test_rec_it_reads_current_state_without_private_access[unknown-moderator]
tests/api/test_final_recovery.py::test_rec_it_reads_current_state_without_private_access[response-loss-company]
tests/api/test_final_recovery.py::test_rec_it_reads_current_state_without_private_access[response-loss-moderator]
tests/api/test_final_recovery.py::test_rec_pa_reads_owned_fields_and_no_history_mutation[confirmed-profile]
tests/api/test_final_recovery.py::test_rec_pa_reads_owned_fields_and_no_history_mutation[confirmed-internship]
tests/api/test_final_recovery.py::test_rec_pa_reads_owned_fields_and_no_history_mutation[unknown-profile]
tests/api/test_final_recovery.py::test_rec_pa_reads_owned_fields_and_no_history_mutation[unknown-internship]
tests/api/test_final_recovery.py::test_rec_pa_reads_owned_fields_and_no_history_mutation[response-loss-profile]
tests/api/test_final_recovery.py::test_rec_pa_reads_owned_fields_and_no_history_mutation[response-loss-internship]
tests/api/test_health.py::test_factory_is_lazy_and_lifespan_initializes_database
tests/api/test_health.py::test_health_returns_500_without_lifespan
tests/api/test_health.py::test_health_returns_safe_500_when_database_becomes_unavailable
tests/api/test_health.py::test_invalid_database_fails_startup
tests/api/test_health.py::test_openapi_and_swagger_expose_public_health
tests/api/test_health.py::test_application_instances_are_isolated_and_need_no_external_connection
tests/api/test_health.py::test_health_rejects_unexpected_query_and_body
tests/api/test_health.py::test_clock_controls_utc_timestamp_and_kyiv_calendar_date
tests/api/test_health.py::test_health_reports_an_unusable_clock_after_successful_startup
tests/api/test_http_errors.py::test_method_not_allowed_envelope_and_allow[PUT-/health-allowed0]
tests/api/test_http_errors.py::test_method_not_allowed_envelope_and_allow[PUT-/api/v1/internships-allowed1]
tests/api/test_http_errors.py::test_method_not_allowed_envelope_and_allow[GET-/api/v1/auth/login-allowed2]
tests/api/test_http_errors.py::test_method_not_allowed_envelope_and_allow[PUT-/api/v1/companies/me/internships/1/candidates-allowed3]
tests/api/test_http_errors.py::test_method_not_allowed_envelope_and_allow[GET-/api/v1/companies/me/internships/1/candidates/APP-000001/status-commands-allowed4]
tests/api/test_http_errors.py::test_other_framework_http_errors_keep_default_handler[401]
tests/api/test_http_errors.py::test_other_framework_http_errors_keep_default_handler[403]
tests/api/test_http_errors.py::test_other_framework_http_errors_keep_default_handler[404]
tests/api/test_http_errors.py::test_other_framework_http_errors_keep_default_handler[409]
tests/api/test_http_errors.py::test_other_framework_http_errors_keep_default_handler[422]
tests/api/test_http_errors.py::test_other_framework_http_errors_keep_default_handler[500]
tests/api/test_http_errors.py::test_err_p03_foreign_and_missing_patch_have_identical_envelopes
tests/api/test_http_errors.py::test_api22_api23_openapi_candidate_projection_has_exactly_seven_fields
tests/api/test_internships.py::test_draft_creation_and_exact_owner_projection
tests/api/test_internships.py::test_company_rbac_and_ownership
tests/api/test_internships.py::test_patch_state_guard_and_rejected_comment[Draft]
tests/api/test_internships.py::test_patch_state_guard_and_rejected_comment[Rejected]
tests/api/test_internships.py::test_patch_state_guard_and_rejected_comment[Pending Review]
tests/api/test_internships.py::test_patch_state_guard_and_rejected_comment[Published]
tests/api/test_internships.py::test_patch_state_guard_and_rejected_comment[Closed]
tests/api/test_internships.py::test_invalid_create_and_patch_do_not_change_database[payload0]
tests/api/test_internships.py::test_invalid_create_and_patch_do_not_change_database[payload1]
tests/api/test_internships.py::test_invalid_create_and_patch_do_not_change_database[payload2]
tests/api/test_internships.py::test_invalid_create_and_patch_do_not_change_database[payload3]
tests/api/test_internships.py::test_invalid_create_and_patch_do_not_change_database[payload4]
tests/api/test_internships.py::test_invalid_create_and_patch_do_not_change_database[payload5]
tests/api/test_internships.py::test_invalid_create_and_patch_do_not_change_database[payload6]
tests/api/test_internships.py::test_invalid_create_and_patch_do_not_change_database[payload7]
tests/api/test_internships.py::test_invalid_create_and_patch_do_not_change_database[payload8]
tests/api/test_internships.py::test_invalid_create_and_patch_do_not_change_database[payload9]
tests/api/test_internships.py::test_invalid_create_and_patch_do_not_change_database[payload10]
tests/api/test_internships.py::test_invalid_create_and_patch_do_not_change_database[payload11]
tests/api/test_internships.py::test_invalid_create_and_patch_do_not_change_database[payload12]
tests/api/test_internships.py::test_invalid_create_and_patch_do_not_change_database[payload13]
tests/api/test_internships.py::test_invalid_create_and_patch_do_not_change_database[payload14]
tests/api/test_internships.py::test_invalid_create_and_patch_do_not_change_database[payload15]
tests/api/test_internships.py::test_invalid_create_and_patch_do_not_change_database[payload16]
tests/api/test_internships.py::test_invalid_create_and_patch_do_not_change_database[payload17]
tests/api/test_internships.py::test_patch_noop_and_omission_null_and_empty_semantics
tests/api/test_internships.py::test_initial_history_fault_rolls_back_draft
tests/api/test_internships.py::test_concurrent_patches_merge_independent_fields
tests/api/test_internships.py::test_draft_title_preserves_ascii_apostrophe_in_response_and_storage
tests/api/test_moderation.py::test_send_queue_rejection_and_resubmission
tests/api/test_moderation.py::test_invalid_commands_and_unknown_cycles_leave_rows_unchanged
tests/api/test_moderation.py::test_reject_comment_boundary[None]
tests/api/test_moderation.py::test_reject_comment_boundary[  ]
tests/api/test_moderation.py::test_reject_comment_boundary[comment2]
tests/api/test_moderation.py::test_two_moderators_same_revision_only_one_commits
tests/api/test_moderation.py::test_history_fault_rolls_back_whole_transition[send]
tests/api/test_moderation.py::test_history_fault_rolls_back_whole_transition[reject]
tests/api/test_moderation.py::test_history_fault_rolls_back_whole_transition[close]
tests/api/test_moderation.py::test_close_preserves_existing_applications_and_history
tests/api/test_moderation.py::test_inconsistent_revision_history_fails_closed
tests/api/test_moderation.py::test_rejected_internship_normalized_patch_is_no_op
tests/api/test_notifications.py::test_dashboard_empty_owned_order_and_latest_unread
tests/api/test_notifications.py::test_notification_errors_keep_ownership_and_no_side_effects
tests/api/test_notifications.py::test_dashboard_keeps_applications_and_notices_in_one_snapshot
tests/api/test_notifications.py::test_rec_mr_dashboard_recovery_after_independent_failures[confirmed]
tests/api/test_notifications.py::test_rec_mr_dashboard_recovery_after_independent_failures[unknown]
tests/api/test_notifications.py::test_rec_mr_dashboard_recovery_after_independent_failures[response-loss]
tests/api/test_notifications.py::test_notification_state_survives_restart_and_fresh_login
tests/api/test_notifications.py::test_notification_openapi_contract
tests/api/test_own_applications.py::test_own_list_orders_all_statuses_and_filters_only_owned_rows
tests/api/test_own_applications.py::test_own_list_rejects_invalid_query_after_role_check[internship_id=0]
tests/api/test_own_applications.py::test_own_list_rejects_invalid_query_after_role_check[internship_id=-1]
tests/api/test_own_applications.py::test_own_list_rejects_invalid_query_after_role_check[internship_id=9223372036854775808]
tests/api/test_own_applications.py::test_own_list_rejects_invalid_query_after_role_check[internship_id=]
tests/api/test_own_applications.py::test_own_list_rejects_invalid_query_after_role_check[internship_id=1.5]
tests/api/test_own_applications.py::test_own_list_rejects_invalid_query_after_role_check[internship_id=1&internship_id=2]
tests/api/test_own_applications.py::test_own_list_rejects_invalid_query_after_role_check[unknown=1]
tests/api/test_own_applications.py::test_own_list_openapi_and_empty_response
tests/api/test_own_applications.py::test_own_details_default_explicit_and_access
tests/api/test_own_applications.py::test_own_details_reads_status_and_history_from_one_snapshot
tests/api/test_own_applications.py::test_details_project_connected_persisted_history_without_writes
tests/api/test_own_applications.py::test_rec_su_recovers_committed_submit_through_own_details
tests/api/test_own_applications.py::test_rec_su_confirmed_precommit_failure_leaves_draft
tests/api/test_own_applications.py::test_rec_su_response_loss_recovers_without_resubmitting
tests/api/test_profile.py::test_initial_profile_patch_omission_and_clear
tests/api/test_profile.py::test_invalid_patch_is_atomic[invalid0]
tests/api/test_profile.py::test_invalid_patch_is_atomic[invalid1]
tests/api/test_profile.py::test_invalid_patch_is_atomic[invalid2]
tests/api/test_profile.py::test_invalid_patch_is_atomic[invalid3]
tests/api/test_profile.py::test_invalid_patch_is_atomic[invalid4]
tests/api/test_profile.py::test_invalid_patch_is_atomic[invalid5]
tests/api/test_profile.py::test_invalid_patch_is_atomic[invalid6]
tests/api/test_profile.py::test_invalid_patch_is_atomic[invalid7]
tests/api/test_profile.py::test_invalid_patch_is_atomic[invalid8]
tests/api/test_profile.py::test_invalid_patch_is_atomic[invalid9]
tests/api/test_profile.py::test_invalid_patch_is_atomic[invalid10]
tests/api/test_profile.py::test_invalid_patch_is_atomic[invalid11]
tests/api/test_profile.py::test_invalid_patch_is_atomic[invalid12]
tests/api/test_profile.py::test_invalid_patch_is_atomic[invalid13]
tests/api/test_profile.py::test_invalid_patch_is_atomic[invalid14]
tests/api/test_profile.py::test_invalid_patch_is_atomic[invalid15]
tests/api/test_profile.py::test_invalid_patch_is_atomic[invalid16]
tests/api/test_profile.py::test_invalid_patch_is_atomic[invalid17]
tests/api/test_profile.py::test_invalid_patch_is_atomic[invalid18]
tests/api/test_profile.py::test_invalid_patch_is_atomic[invalid19]
tests/api/test_profile.py::test_invalid_patch_is_atomic[invalid20]
tests/api/test_profile.py::test_invalid_patch_is_atomic[invalid21]
tests/api/test_profile.py::test_invalid_patch_is_atomic[invalid22]
tests/api/test_profile.py::test_boundaries_and_normalized_noop
tests/api/test_profile.py::test_authentication_and_role_isolation
tests/api/test_profile.py::test_missing_profile_is_internal_error
tests/api/test_profile.py::test_write_failure_rolls_back
tests/api/test_profile.py::test_concurrent_patches_merge_independent_fields
tests/api/test_profile.py::test_rejected_phone_only_patch_preserves_initial_profile
tests/api/test_rbac.py::test_rbac_authenticates_all_product_roles_and_denies_wrong_roles[Student-200]
tests/api/test_rbac.py::test_rbac_authenticates_all_product_roles_and_denies_wrong_roles[Company Representative-403]
tests/api/test_rbac.py::test_rbac_authenticates_all_product_roles_and_denies_wrong_roles[Moderator-403]
tests/api/test_rbac.py::test_expiry_exact_boundary_revocation_and_admin_exclusion
tests/api/test_rbac.py::test_clock_regression_fails_closed_for_read_and_logout
tests/concurrency/test_application_races.py::test_withdraw_accept_has_one_winner[accept-first]
tests/concurrency/test_application_races.py::test_withdraw_accept_has_one_winner[withdraw-first]
tests/concurrency/test_application_races.py::test_withdraw_accept_has_one_winner[race]
tests/concurrency/test_final_races.py::test_ct05_effects_in_both_history_tables[close-first]
tests/concurrency/test_final_races.py::test_ct05_effects_in_both_history_tables[submit-first]
tests/concurrency/test_final_races.py::test_ct05_effects_in_both_history_tables[concurrent]
tests/concurrency/test_same_key_lww.py::test_concurrent_patches_to_same_key_follow_commit_order[a-then-b]
tests/concurrency/test_same_key_lww.py::test_concurrent_patches_to_same_key_follow_commit_order[b-then-a]
tests/repository/test_application_tx.py::test_pair_exclusion_and_owner_lookup
tests/repository/test_application_tx.py::test_conditional_update_only_submits_owned_draft_once
tests/repository/test_application_withdraw_tx.py::test_withdraw_repository_checks_owner_expected_state_and_allowed_sources
tests/repository/test_backup_restore.py::test_backup_restore_preserves_records_and_invalidates_restored_token
tests/repository/test_backup_restore.py::test_restore_refuses_active_existing_and_invalid_paths_without_publication
tests/repository/test_db_init.py::test_initialization_creates_the_normative_schema
tests/repository/test_db_init.py::test_reinitialization_preserves_data
tests/repository/test_db_init.py::test_connection_settings_and_fk_enforcement
tests/repository/test_db_init.py::test_application_reference_and_partial_unique_index
tests/repository/test_db_init.py::test_initialization_rolls_back_after_ddl_error
tests/repository/test_history.py::test_history_orders_by_timestamp_then_committed_id_and_scopes_application
tests/repository/test_notification_persistence.py::test_notification_persistence_scoped_read_and_one_time_update
tests/repository/test_runtime_preflight.py::test_runtime_sqlite_capabilities_and_rollback
tests/repository/test_runtime_preflight.py::test_core_health_and_file_isolation_without_llm
tests/repository/test_uow.py::test_explicit_commit_persists_data_and_closes_connection
tests/repository/test_uow.py::test_body_error_is_preserved_and_all_writes_are_rolled_back
tests/repository/test_uow.py::test_normal_exit_without_commit_rolls_back
tests/repository/test_uow.py::test_read_transaction_is_deferred_and_read_only
tests/repository/test_uow.py::test_write_locks_before_body_and_failed_begin_closes_connection
tests/repository/test_uow.py::test_rejected_commit_propagates_and_is_not_retried
tests/repository/test_uow.py::test_error_reported_after_commit_does_not_trigger_rollback_or_replay
tests/repository/test_uow.py::test_rollback_error_does_not_replace_primary_error
tests/unit/test_catalogue_predicates.py::test_task_a[omitted]
tests/unit/test_catalogue_predicates.py::test_task_a[match]
tests/unit/test_catalogue_predicates.py::test_task_a[different]
tests/unit/test_catalogue_predicates.py::test_task_a[repeat_without_mutation]
tests/unit/test_catalogue_predicates.py::test_task_b[omitted]
tests/unit/test_catalogue_predicates.py::test_task_b[match]
tests/unit/test_catalogue_predicates.py::test_task_b[different]
tests/unit/test_catalogue_predicates.py::test_task_b[repeat_without_mutation]
tests/unit/test_cli.py::test_cli_bootstrap_and_staff_provisioning
tests/unit/test_cli.py::test_concurrent_bootstrap_creates_one_first_admin
tests/unit/test_cli.py::test_session_maintenance_removes_only_eligible_sessions
tests/unit/test_cli_maintenance.py::test_backup_restore_cli_requires_authorization_and_offline_confirmation
tests/unit/test_cli_maintenance.py::test_retention_boundary_repeated_run_and_clock_failure

============================== warnings summary ===============================
..\AppData\Local\Temp\sim-marko-lr3-hum04\venv\Lib\site-packages\fastapi\testclient.py:1
  C:\Users\drmak\AppData\Local\Temp\sim-marko-lr3-hum04\venv\Lib\site-packages\fastapi\testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
    from starlette.testclient import TestClient as TestClient  # noqa

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
332 tests collected in 0.82s

```

</details>


### baseline-collection.txt

SHA-256 оригінального файлу: 09C225C90AB570DD5C3848E653766ECC4CD7E959EF5976EBFC40334D9B36C174

<details>
<summary>Повний лог виконання</summary>

```text
tests/api/test_a01_review_regressions.py::test_internship_service_return_annotations[list_company_internships]
tests/api/test_a01_review_regressions.py::test_internship_service_return_annotations[moderation_queue]
tests/api/test_a01_review_regressions.py::test_internship_service_return_annotations[catalogue]
tests/api/test_a01_review_regressions.py::test_api_modules_import_and_openapi_matches_ai_draft
tests/api/test_a01_review_regressions.py::test_application_creation_rejects_invalid_id[0]
tests/api/test_a01_review_regressions.py::test_application_creation_rejects_invalid_id[-1]
tests/api/test_a01_review_regressions.py::test_application_creation_rejects_invalid_id[9223372036854775808]
tests/api/test_a01_review_regressions.py::test_application_creation_rejects_invalid_id[\uff11\uff12]
tests/api/test_a01_review_regressions.py::test_application_command_preserves_lookup_validation_and_conflict_priority
tests/api/test_application_resume.py::test_resume_preserves_draft_and_returns_eligibility[False-False-None]
tests/api/test_application_resume.py::test_resume_preserves_draft_and_returns_eligibility[False-True-DEADLINE_EXPIRED]
tests/api/test_application_resume.py::test_resume_preserves_draft_and_returns_eligibility[True-True-CLOSED]
tests/api/test_application_resume.py::test_resume_checks_access_then_query_and_state
tests/api/test_application_resume.py::test_resume_openapi_declares_view_history_and_response
tests/api/test_application_save.py::test_save_draft_is_a_repeatable_no_op[False-False]
tests/api/test_application_save.py::test_save_draft_is_a_repeatable_no_op[False-True]
tests/api/test_application_save.py::test_save_draft_is_a_repeatable_no_op[True-True]
tests/api/test_application_save.py::test_save_draft_rejects_foreign_body_query_and_non_draft
tests/api/test_application_save.py::test_save_draft_openapi_has_no_body_or_query
tests/api/test_application_status.py::test_submit_preserves_reference_and_records_timestamp_once
tests/api/test_application_status.py::test_owned_draft_cannot_transition_to_accepted
tests/api/test_application_status.py::test_access_validation_and_state_priority
tests/api/test_application_status.py::test_committed_close_and_submit_order[False]
tests/api/test_application_status.py::test_committed_close_and_submit_order[True]
tests/api/test_application_status.py::test_submit_after_kyiv_deadline_leaves_draft_unchanged
tests/api/test_application_status.py::test_concurrent_close_and_submit_preserve_committed_order
tests/api/test_application_status.py::test_submit_excludes_own_draft_and_applies_pair_guard[Accepted-APPLY_ACCEPTED]
tests/api/test_application_status.py::test_submit_excludes_own_draft_and_applies_pair_guard[Submitted-APPLY_ACTIVE]
tests/api/test_application_status.py::test_session_revocation_between_preflight_and_write
tests/api/test_application_status.py::test_concurrent_submit_commits_once
tests/api/test_application_status.py::test_history_failure_rolls_back_submit
tests/api/test_application_status.py::test_unknown_commit_does_not_repeat_submit
tests/api/test_application_withdraw.py::test_withdraw_preserves_identity_and_submitted_at_after_expiry[False-Submitted]
tests/api/test_application_withdraw.py::test_withdraw_preserves_identity_and_submitted_at_after_expiry[False-Under Review]
tests/api/test_application_withdraw.py::test_withdraw_preserves_identity_and_submitted_at_after_expiry[False-Interview]
tests/api/test_application_withdraw.py::test_withdraw_preserves_identity_and_submitted_at_after_expiry[True-Submitted]
tests/api/test_application_withdraw.py::test_withdraw_preserves_identity_and_submitted_at_after_expiry[True-Under Review]
tests/api/test_application_withdraw.py::test_withdraw_preserves_identity_and_submitted_at_after_expiry[True-Interview]
tests/api/test_application_withdraw.py::test_withdraw_rejects_terminal_state[Accepted]
tests/api/test_application_withdraw.py::test_withdraw_rejects_terminal_state[Rejected]
tests/api/test_application_withdraw.py::test_withdraw_rejects_terminal_state[Withdrawn]
tests/api/test_application_withdraw.py::test_concurrent_withdraw_commits_one_event
tests/api/test_application_withdraw.py::test_withdraw_history_failure_rolls_back_status
tests/api/test_application_withdraw.py::test_withdraw_requires_owned_application_and_current_state
tests/api/test_applications.py::test_creation_returns_generated_reference_and_one_initial_event[Draft]
tests/api/test_applications.py::test_creation_returns_generated_reference_and_one_initial_event[Submitted]
tests/api/test_applications.py::test_deadline_and_state_precedence
tests/api/test_applications.py::test_existing_application_status_controls_reapply[Accepted]
tests/api/test_applications.py::test_existing_application_status_controls_reapply[Rejected]
tests/api/test_applications.py::test_existing_application_status_controls_reapply[Withdrawn]
tests/api/test_applications.py::test_role_visibility_and_strict_input
tests/api/test_applications.py::test_session_is_rechecked_in_write_transaction
tests/api/test_applications.py::test_simultaneous_draft_and_submitted_are_one_blocking_pair
tests/api/test_applications.py::test_initial_history_error_rolls_back_whole_creation
tests/api/test_applications.py::test_close_race_preserves_committed_application_or_blocks_creation
tests/api/test_applications.py::test_unknown_commit_does_not_repeat_application_creation
tests/api/test_auth.py::test_student_signup_stores_only_hash_and_digest
tests/api/test_auth.py::test_company_signup_links_owner_and_allows_equal_company_names
tests/api/test_auth.py::test_duplicate_is_global_across_roles_after_normalization
tests/api/test_auth.py::test_public_signup_rejects_staff[Moderator]
tests/api/test_auth.py::test_public_signup_rejects_staff[System Administrator]
tests/api/test_auth.py::test_password_limits_are_unicode_code_points[14-422]
tests/api/test_auth.py::test_password_limits_are_unicode_code_points[15-201]
tests/api/test_auth.py::test_password_limits_are_unicode_code_points[128-201]
tests/api/test_auth.py::test_password_limits_are_unicode_code_points[129-422]
tests/api/test_auth.py::test_signup_rejects_invalid_fields_without_echoing_input[payload0]
tests/api/test_auth.py::test_signup_rejects_invalid_fields_without_echoing_input[payload1]
tests/api/test_auth.py::test_signup_rejects_invalid_fields_without_echoing_input[payload2]
tests/api/test_auth.py::test_signup_rejects_invalid_fields_without_echoing_input[payload3]
tests/api/test_auth.py::test_signup_rejects_invalid_fields_without_echoing_input[payload4]
tests/api/test_auth.py::test_signup_rejects_invalid_fields_without_echoing_input[payload5]
tests/api/test_auth.py::test_signup_rejects_invalid_fields_without_echoing_input[payload6]
tests/api/test_auth.py::test_signup_rolls_back_if_dependent_write_fails[payload0-trigger0]
tests/api/test_auth.py::test_signup_rolls_back_if_dependent_write_fails[payload1-trigger1]
tests/api/test_auth.py::test_signup_rolls_back_if_dependent_write_fails[payload2-trigger2]
tests/api/test_auth.py::test_signup_rolls_back_if_dependent_write_fails[payload3-trigger3]
tests/api/test_auth.py::test_concurrent_signup_with_same_normalized_email
tests/api/test_auth.py::test_unknown_commit_returns_no_token_and_does_not_repeat
tests/api/test_auth.py::test_signup_clock_failure_rolls_back
tests/api/test_auth.py::test_openapi_documents_both_public_signup_variants
tests/api/test_auth.py::test_signup_transport_errors[{"role":"Student","role":"Student"}-application/json-400-MALFORMED_JSON]
tests/api/test_auth.py::test_signup_transport_errors[{"email":NaN}-application/json-400-MALFORMED_JSON]
tests/api/test_auth.py::test_signup_transport_errors[{-application/json-400-MALFORMED_JSON]
tests/api/test_auth.py::test_signup_transport_errors[{}-text/plain-415-UNSUPPORTED_MEDIA_TYPE]
tests/api/test_auth.py::test_signup_transport_errors[body4-application/json-413-PAYLOAD_TOO_LARGE]
tests/api/test_auth.py::test_login_logout_and_independent_sessions
tests/api/test_auth.py::test_login_unknown_and_wrong_password_are_indistinguishable
tests/api/test_auth.py::test_logout_rejects_missing_invalid_and_unknown_bearer[None]
tests/api/test_auth.py::test_logout_rejects_missing_invalid_and_unknown_bearer[Basic YQ==]
tests/api/test_auth.py::test_logout_rejects_missing_invalid_and_unknown_bearer[Bearer invalid]
tests/api/test_auth.py::test_logout_rejects_missing_invalid_and_unknown_bearer[Bearer AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA]
tests/api/test_auth.py::test_login_session_insert_failure_and_concurrent_logout
tests/api/test_candidate_status.py::test_company_transitions_stay_valid_after_closure_and_expiry[Published-Submitted-Under Review]
tests/api/test_candidate_status.py::test_company_transitions_stay_valid_after_closure_and_expiry[Published-Under Review-Interview]
tests/api/test_candidate_status.py::test_company_transitions_stay_valid_after_closure_and_expiry[Published-Under Review-Rejected]
tests/api/test_candidate_status.py::test_company_transitions_stay_valid_after_closure_and_expiry[Published-Interview-Accepted]
tests/api/test_candidate_status.py::test_company_transitions_stay_valid_after_closure_and_expiry[Published-Interview-Rejected]
tests/api/test_candidate_status.py::test_company_transitions_stay_valid_after_closure_and_expiry[Closed-Submitted-Under Review]
tests/api/test_candidate_status.py::test_company_transitions_stay_valid_after_closure_and_expiry[Closed-Under Review-Interview]
tests/api/test_candidate_status.py::test_company_transitions_stay_valid_after_closure_and_expiry[Closed-Under Review-Rejected]
tests/api/test_candidate_status.py::test_company_transitions_stay_valid_after_closure_and_expiry[Closed-Interview-Accepted]
tests/api/test_candidate_status.py::test_company_transitions_stay_valid_after_closure_and_expiry[Closed-Interview-Rejected]
tests/api/test_candidate_status.py::test_forbidden_company_command_is_read_only[Withdrawn-Accepted]
tests/api/test_candidate_status.py::test_forbidden_company_command_is_read_only[Accepted-Rejected]
tests/api/test_candidate_status.py::test_forbidden_company_command_is_read_only[Rejected-Interview]
tests/api/test_candidate_status.py::test_forbidden_company_command_is_read_only[Submitted-Accepted]
tests/api/test_candidate_status.py::test_forbidden_company_command_is_read_only[Under Review-Under Review]
tests/api/test_candidate_status.py::test_forbidden_company_command_is_read_only[Interview-Draft]
tests/api/test_candidate_status.py::test_reject_with_stale_under_review_expectation_preserves_interview
tests/api/test_candidate_status.py::test_candidate_command_checks_scope_before_business_input
tests/api/test_candidate_status.py::test_accept_rolls_back_if_history_or_notification_insert_fails[application_status_history]
tests/api/test_candidate_status.py::test_accept_rolls_back_if_history_or_notification_insert_fails[accepted_notification]
tests/api/test_candidate_status.py::test_accept_does_not_replay_after_unknown_commit
tests/api/test_candidate_status.py::test_candidate_command_openapi_matches_contract
tests/api/test_candidates.py::test_candidate_visibility_exact_projection_and_order
tests/api/test_candidates.py::test_candidate_profile_is_live_and_withdrawn_only_has_empty_main
tests/api/test_candidates.py::test_candidate_access_and_error_precedence
tests/api/test_candidates.py::test_owned_internship_status_does_not_limit_reading_candidates[Draft]
tests/api/test_candidates.py::test_owned_internship_status_does_not_limit_reading_candidates[Pending Review]
tests/api/test_candidates.py::test_owned_internship_status_does_not_limit_reading_candidates[Rejected]
tests/api/test_candidates.py::test_owned_internship_status_does_not_limit_reading_candidates[Closed]
tests/api/test_candidates.py::test_candidate_read_keeps_one_snapshot
tests/api/test_candidates.py::test_candidate_openapi_matches_contract
tests/api/test_catalogue.py::test_catalogue_status_projection_role_and_order
tests/api/test_catalogue.py::test_deadline_is_inclusive_until_kyiv_midnight
tests/api/test_catalogue.py::test_apply_reason_precedence_with_persisted_applications
tests/api/test_catalogue.py::test_close_removes_catalogue_card_but_keeps_direct_details
tests/api/test_catalogue.py::test_search_uses_unicode_substrings_only_in_contract_fields
tests/api/test_catalogue.py::test_all_filters_intersect_and_reset_keeps_catalogue_order
tests/api/test_catalogue.py::test_catalogue_rejects_invalid_and_repeated_query_parameters
tests/api/test_catalogue.py::test_direction_filter_alone_matches_only_normalized_exact_value
tests/api/test_final_guards.py::test_all_protected_routes_role_matrix
tests/api/test_final_guards.py::test_lock_error_is_sanitized_and_distinct_from_business_conflict
tests/api/test_final_guards.py::test_clock_regression_fails_closed_for_real_core_read_and_write
tests/api/test_final_recovery.py::test_rec_sg_signup_recovers_with_explicit_login[confirmed]
tests/api/test_final_recovery.py::test_rec_sg_signup_recovers_with_explicit_login[unknown]
tests/api/test_final_recovery.py::test_rec_sg_signup_recovers_with_explicit_login[response-loss]
tests/api/test_final_recovery.py::test_rec_li_only_explicit_new_login_issues_a_token[confirmed]
tests/api/test_final_recovery.py::test_rec_li_only_explicit_new_login_issues_a_token[unknown]
tests/api/test_final_recovery.py::test_rec_li_only_explicit_new_login_issues_a_token[response-loss]
tests/api/test_final_recovery.py::test_rec_lo_checks_revocation_without_reusing_token[confirmed]
tests/api/test_final_recovery.py::test_rec_lo_checks_revocation_without_reusing_token[unknown]
tests/api/test_final_recovery.py::test_rec_lo_checks_revocation_without_reusing_token[response-loss]
tests/api/test_final_recovery.py::test_rec_ca_recovers_from_own_application_list_and_history[confirmed]
tests/api/test_final_recovery.py::test_rec_ca_recovers_from_own_application_list_and_history[unknown]
tests/api/test_final_recovery.py::test_rec_ca_recovers_from_own_application_list_and_history[response-loss]
tests/api/test_final_recovery.py::test_rec_tr_reads_scoped_transition_result[confirmed-student]
tests/api/test_final_recovery.py::test_rec_tr_reads_scoped_transition_result[confirmed-company]
tests/api/test_final_recovery.py::test_rec_tr_reads_scoped_transition_result[unknown-student]
tests/api/test_final_recovery.py::test_rec_tr_reads_scoped_transition_result[unknown-company]
tests/api/test_final_recovery.py::test_rec_tr_reads_scoped_transition_result[response-loss-student]
tests/api/test_final_recovery.py::test_rec_tr_reads_scoped_transition_result[response-loss-company]
tests/api/test_final_recovery.py::test_rec_ci_reads_own_list_then_details[confirmed]
tests/api/test_final_recovery.py::test_rec_ci_reads_own_list_then_details[unknown]
tests/api/test_final_recovery.py::test_rec_ci_reads_own_list_then_details[response-loss]
tests/api/test_final_recovery.py::test_rec_it_reads_current_state_without_private_access[confirmed-company]
tests/api/test_final_recovery.py::test_rec_it_reads_current_state_without_private_access[confirmed-moderator]
tests/api/test_final_recovery.py::test_rec_it_reads_current_state_without_private_access[unknown-company]
tests/api/test_final_recovery.py::test_rec_it_reads_current_state_without_private_access[unknown-moderator]
tests/api/test_final_recovery.py::test_rec_it_reads_current_state_without_private_access[response-loss-company]
tests/api/test_final_recovery.py::test_rec_it_reads_current_state_without_private_access[response-loss-moderator]
tests/api/test_final_recovery.py::test_rec_pa_reads_owned_fields_and_no_history_mutation[confirmed-profile]
tests/api/test_final_recovery.py::test_rec_pa_reads_owned_fields_and_no_history_mutation[confirmed-internship]
tests/api/test_final_recovery.py::test_rec_pa_reads_owned_fields_and_no_history_mutation[unknown-profile]
tests/api/test_final_recovery.py::test_rec_pa_reads_owned_fields_and_no_history_mutation[unknown-internship]
tests/api/test_final_recovery.py::test_rec_pa_reads_owned_fields_and_no_history_mutation[response-loss-profile]
tests/api/test_final_recovery.py::test_rec_pa_reads_owned_fields_and_no_history_mutation[response-loss-internship]
tests/api/test_health.py::test_factory_is_lazy_and_lifespan_initializes_database
tests/api/test_health.py::test_health_returns_500_without_lifespan
tests/api/test_health.py::test_health_returns_safe_500_when_database_becomes_unavailable
tests/api/test_health.py::test_invalid_database_fails_startup
tests/api/test_health.py::test_openapi_and_swagger_expose_public_health
tests/api/test_health.py::test_application_instances_are_isolated_and_need_no_external_connection
tests/api/test_health.py::test_health_rejects_unexpected_query_and_body
tests/api/test_health.py::test_clock_controls_utc_timestamp_and_kyiv_calendar_date
tests/api/test_health.py::test_health_reports_an_unusable_clock_after_successful_startup
tests/api/test_http_errors.py::test_method_not_allowed_envelope_and_allow[PUT-/health-allowed0]
tests/api/test_http_errors.py::test_method_not_allowed_envelope_and_allow[PUT-/api/v1/internships-allowed1]
tests/api/test_http_errors.py::test_method_not_allowed_envelope_and_allow[GET-/api/v1/auth/login-allowed2]
tests/api/test_http_errors.py::test_method_not_allowed_envelope_and_allow[PUT-/api/v1/companies/me/internships/1/candidates-allowed3]
tests/api/test_http_errors.py::test_method_not_allowed_envelope_and_allow[GET-/api/v1/companies/me/internships/1/candidates/APP-000001/status-commands-allowed4]
tests/api/test_http_errors.py::test_other_framework_http_errors_keep_default_handler[401]
tests/api/test_http_errors.py::test_other_framework_http_errors_keep_default_handler[403]
tests/api/test_http_errors.py::test_other_framework_http_errors_keep_default_handler[404]
tests/api/test_http_errors.py::test_other_framework_http_errors_keep_default_handler[409]
tests/api/test_http_errors.py::test_other_framework_http_errors_keep_default_handler[422]
tests/api/test_http_errors.py::test_other_framework_http_errors_keep_default_handler[500]
tests/api/test_http_errors.py::test_err_p03_foreign_and_missing_patch_have_identical_envelopes
tests/api/test_http_errors.py::test_api22_api23_openapi_candidate_projection_has_exactly_seven_fields
tests/api/test_internships.py::test_draft_creation_and_exact_owner_projection
tests/api/test_internships.py::test_company_rbac_and_ownership
tests/api/test_internships.py::test_patch_state_guard_and_rejected_comment[Draft]
tests/api/test_internships.py::test_patch_state_guard_and_rejected_comment[Rejected]
tests/api/test_internships.py::test_patch_state_guard_and_rejected_comment[Pending Review]
tests/api/test_internships.py::test_patch_state_guard_and_rejected_comment[Published]
tests/api/test_internships.py::test_patch_state_guard_and_rejected_comment[Closed]
tests/api/test_internships.py::test_invalid_create_and_patch_do_not_change_database[payload0]
tests/api/test_internships.py::test_invalid_create_and_patch_do_not_change_database[payload1]
tests/api/test_internships.py::test_invalid_create_and_patch_do_not_change_database[payload2]
tests/api/test_internships.py::test_invalid_create_and_patch_do_not_change_database[payload3]
tests/api/test_internships.py::test_invalid_create_and_patch_do_not_change_database[payload4]
tests/api/test_internships.py::test_invalid_create_and_patch_do_not_change_database[payload5]
tests/api/test_internships.py::test_invalid_create_and_patch_do_not_change_database[payload6]
tests/api/test_internships.py::test_invalid_create_and_patch_do_not_change_database[payload7]
tests/api/test_internships.py::test_invalid_create_and_patch_do_not_change_database[payload8]
tests/api/test_internships.py::test_invalid_create_and_patch_do_not_change_database[payload9]
tests/api/test_internships.py::test_invalid_create_and_patch_do_not_change_database[payload10]
tests/api/test_internships.py::test_invalid_create_and_patch_do_not_change_database[payload11]
tests/api/test_internships.py::test_invalid_create_and_patch_do_not_change_database[payload12]
tests/api/test_internships.py::test_invalid_create_and_patch_do_not_change_database[payload13]
tests/api/test_internships.py::test_invalid_create_and_patch_do_not_change_database[payload14]
tests/api/test_internships.py::test_invalid_create_and_patch_do_not_change_database[payload15]
tests/api/test_internships.py::test_invalid_create_and_patch_do_not_change_database[payload16]
tests/api/test_internships.py::test_invalid_create_and_patch_do_not_change_database[payload17]
tests/api/test_internships.py::test_patch_noop_and_omission_null_and_empty_semantics
tests/api/test_internships.py::test_initial_history_fault_rolls_back_draft
tests/api/test_internships.py::test_concurrent_patches_merge_independent_fields
tests/api/test_internships.py::test_draft_title_preserves_ascii_apostrophe_in_response_and_storage
tests/api/test_moderation.py::test_send_queue_rejection_and_resubmission
tests/api/test_moderation.py::test_invalid_commands_and_unknown_cycles_leave_rows_unchanged
tests/api/test_moderation.py::test_reject_comment_boundary[None]
tests/api/test_moderation.py::test_reject_comment_boundary[  ]
tests/api/test_moderation.py::test_reject_comment_boundary[comment2]
tests/api/test_moderation.py::test_two_moderators_same_revision_only_one_commits
tests/api/test_moderation.py::test_history_fault_rolls_back_whole_transition[send]
tests/api/test_moderation.py::test_history_fault_rolls_back_whole_transition[reject]
tests/api/test_moderation.py::test_history_fault_rolls_back_whole_transition[close]
tests/api/test_moderation.py::test_close_preserves_existing_applications_and_history
tests/api/test_moderation.py::test_inconsistent_revision_history_fails_closed
tests/api/test_moderation.py::test_rejected_internship_normalized_patch_is_no_op
tests/api/test_notifications.py::test_dashboard_empty_owned_order_and_latest_unread
tests/api/test_notifications.py::test_notification_errors_keep_ownership_and_no_side_effects
tests/api/test_notifications.py::test_dashboard_keeps_applications_and_notices_in_one_snapshot
tests/api/test_notifications.py::test_rec_mr_dashboard_recovery_after_independent_failures[confirmed]
tests/api/test_notifications.py::test_rec_mr_dashboard_recovery_after_independent_failures[unknown]
tests/api/test_notifications.py::test_rec_mr_dashboard_recovery_after_independent_failures[response-loss]
tests/api/test_notifications.py::test_notification_state_survives_restart_and_fresh_login
tests/api/test_notifications.py::test_notification_openapi_contract
tests/api/test_own_applications.py::test_own_list_orders_all_statuses_and_filters_only_owned_rows
tests/api/test_own_applications.py::test_own_list_rejects_invalid_query_after_role_check[internship_id=0]
tests/api/test_own_applications.py::test_own_list_rejects_invalid_query_after_role_check[internship_id=-1]
tests/api/test_own_applications.py::test_own_list_rejects_invalid_query_after_role_check[internship_id=9223372036854775808]
tests/api/test_own_applications.py::test_own_list_rejects_invalid_query_after_role_check[internship_id=]
tests/api/test_own_applications.py::test_own_list_rejects_invalid_query_after_role_check[internship_id=1.5]
tests/api/test_own_applications.py::test_own_list_rejects_invalid_query_after_role_check[internship_id=1&internship_id=2]
tests/api/test_own_applications.py::test_own_list_rejects_invalid_query_after_role_check[unknown=1]
tests/api/test_own_applications.py::test_own_list_openapi_and_empty_response
tests/api/test_own_applications.py::test_own_details_default_explicit_and_access
tests/api/test_own_applications.py::test_own_details_reads_status_and_history_from_one_snapshot
tests/api/test_own_applications.py::test_details_project_connected_persisted_history_without_writes
tests/api/test_own_applications.py::test_rec_su_recovers_committed_submit_through_own_details
tests/api/test_own_applications.py::test_rec_su_confirmed_precommit_failure_leaves_draft
tests/api/test_own_applications.py::test_rec_su_response_loss_recovers_without_resubmitting
tests/api/test_profile.py::test_initial_profile_patch_omission_and_clear
tests/api/test_profile.py::test_invalid_patch_is_atomic[invalid0]
tests/api/test_profile.py::test_invalid_patch_is_atomic[invalid1]
tests/api/test_profile.py::test_invalid_patch_is_atomic[invalid2]
tests/api/test_profile.py::test_invalid_patch_is_atomic[invalid3]
tests/api/test_profile.py::test_invalid_patch_is_atomic[invalid4]
tests/api/test_profile.py::test_invalid_patch_is_atomic[invalid5]
tests/api/test_profile.py::test_invalid_patch_is_atomic[invalid6]
tests/api/test_profile.py::test_invalid_patch_is_atomic[invalid7]
tests/api/test_profile.py::test_invalid_patch_is_atomic[invalid8]
tests/api/test_profile.py::test_invalid_patch_is_atomic[invalid9]
tests/api/test_profile.py::test_invalid_patch_is_atomic[invalid10]
tests/api/test_profile.py::test_invalid_patch_is_atomic[invalid11]
tests/api/test_profile.py::test_invalid_patch_is_atomic[invalid12]
tests/api/test_profile.py::test_invalid_patch_is_atomic[invalid13]
tests/api/test_profile.py::test_invalid_patch_is_atomic[invalid14]
tests/api/test_profile.py::test_invalid_patch_is_atomic[invalid15]
tests/api/test_profile.py::test_invalid_patch_is_atomic[invalid16]
tests/api/test_profile.py::test_invalid_patch_is_atomic[invalid17]
tests/api/test_profile.py::test_invalid_patch_is_atomic[invalid18]
tests/api/test_profile.py::test_invalid_patch_is_atomic[invalid19]
tests/api/test_profile.py::test_invalid_patch_is_atomic[invalid20]
tests/api/test_profile.py::test_invalid_patch_is_atomic[invalid21]
tests/api/test_profile.py::test_invalid_patch_is_atomic[invalid22]
tests/api/test_profile.py::test_boundaries_and_normalized_noop
tests/api/test_profile.py::test_authentication_and_role_isolation
tests/api/test_profile.py::test_missing_profile_is_internal_error
tests/api/test_profile.py::test_write_failure_rolls_back
tests/api/test_profile.py::test_concurrent_patches_merge_independent_fields
tests/api/test_profile.py::test_rejected_phone_only_patch_preserves_initial_profile
tests/api/test_rbac.py::test_rbac_authenticates_all_product_roles_and_denies_wrong_roles[Student-200]
tests/api/test_rbac.py::test_rbac_authenticates_all_product_roles_and_denies_wrong_roles[Company Representative-403]
tests/api/test_rbac.py::test_rbac_authenticates_all_product_roles_and_denies_wrong_roles[Moderator-403]
tests/api/test_rbac.py::test_expiry_exact_boundary_revocation_and_admin_exclusion
tests/api/test_rbac.py::test_clock_regression_fails_closed_for_read_and_logout
tests/concurrency/test_application_races.py::test_withdraw_accept_has_one_winner[accept-first]
tests/concurrency/test_application_races.py::test_withdraw_accept_has_one_winner[withdraw-first]
tests/concurrency/test_application_races.py::test_withdraw_accept_has_one_winner[race]
tests/concurrency/test_final_races.py::test_ct05_effects_in_both_history_tables[close-first]
tests/concurrency/test_final_races.py::test_ct05_effects_in_both_history_tables[submit-first]
tests/concurrency/test_final_races.py::test_ct05_effects_in_both_history_tables[concurrent]
tests/concurrency/test_same_key_lww.py::test_concurrent_patches_to_same_key_follow_commit_order[a-then-b]
tests/concurrency/test_same_key_lww.py::test_concurrent_patches_to_same_key_follow_commit_order[b-then-a]
tests/repository/test_application_tx.py::test_pair_exclusion_and_owner_lookup
tests/repository/test_application_tx.py::test_conditional_update_only_submits_owned_draft_once
tests/repository/test_application_withdraw_tx.py::test_withdraw_repository_checks_owner_expected_state_and_allowed_sources
tests/repository/test_backup_restore.py::test_backup_restore_preserves_records_and_invalidates_restored_token
tests/repository/test_backup_restore.py::test_restore_refuses_active_existing_and_invalid_paths_without_publication
tests/repository/test_db_init.py::test_initialization_creates_the_normative_schema
tests/repository/test_db_init.py::test_reinitialization_preserves_data
tests/repository/test_db_init.py::test_connection_settings_and_fk_enforcement
tests/repository/test_db_init.py::test_application_reference_and_partial_unique_index
tests/repository/test_db_init.py::test_initialization_rolls_back_after_ddl_error
tests/repository/test_history.py::test_history_orders_by_timestamp_then_committed_id_and_scopes_application
tests/repository/test_notification_persistence.py::test_notification_persistence_scoped_read_and_one_time_update
tests/repository/test_runtime_preflight.py::test_runtime_sqlite_capabilities_and_rollback
tests/repository/test_runtime_preflight.py::test_core_health_and_file_isolation_without_llm
tests/repository/test_uow.py::test_explicit_commit_persists_data_and_closes_connection
tests/repository/test_uow.py::test_body_error_is_preserved_and_all_writes_are_rolled_back
tests/repository/test_uow.py::test_normal_exit_without_commit_rolls_back
tests/repository/test_uow.py::test_read_transaction_is_deferred_and_read_only
tests/repository/test_uow.py::test_write_locks_before_body_and_failed_begin_closes_connection
tests/repository/test_uow.py::test_rejected_commit_propagates_and_is_not_retried
tests/repository/test_uow.py::test_error_reported_after_commit_does_not_trigger_rollback_or_replay
tests/repository/test_uow.py::test_rollback_error_does_not_replace_primary_error
tests/unit/test_catalogue_predicates.py::test_task_a[omitted]
tests/unit/test_catalogue_predicates.py::test_task_a[match]
tests/unit/test_catalogue_predicates.py::test_task_a[different]
tests/unit/test_catalogue_predicates.py::test_task_a[repeat_without_mutation]
tests/unit/test_catalogue_predicates.py::test_task_b[omitted]
tests/unit/test_catalogue_predicates.py::test_task_b[match]
tests/unit/test_catalogue_predicates.py::test_task_b[different]
tests/unit/test_catalogue_predicates.py::test_task_b[repeat_without_mutation]
tests/unit/test_cli.py::test_cli_bootstrap_and_staff_provisioning
tests/unit/test_cli.py::test_concurrent_bootstrap_creates_one_first_admin
tests/unit/test_cli.py::test_session_maintenance_removes_only_eligible_sessions
tests/unit/test_cli_maintenance.py::test_backup_restore_cli_requires_authorization_and_offline_confirmation
tests/unit/test_cli_maintenance.py::test_retention_boundary_repeated_run_and_clock_failure

============================== warnings summary ===============================
..\venv\Lib\site-packages\fastapi\testclient.py:1
  C:\Users\drmak\AppData\Local\Temp\sim-marko-lr3-hum04\venv\Lib\site-packages\fastapi\testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
    from starlette.testclient import TestClient as TestClient  # noqa

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
331 tests collected in 1.16s

```

</details>


### node-comparison.txt

SHA-256 оригінального файлу: 55CE0575127B091B76E01C172CF39D9615C80C351D9DCF5C83101A591207A28A

<details>
<summary>Повний лог виконання</summary>

```text
Baseline nodes: 331
Current nodes: 332


InputObject   : tests/api/test_applications.py::test_rejected_profile_patch_does_not_prevent_application_draft_creation
SideIndicator : =>





```

</details>


### hum04-full-pytest.txt

SHA-256 оригінального файлу: 6D10DCF4E88CBA3114E89CE307D5D4C2946418C15F9BB6ED7CB8B69A7005C4E5

<details>
<summary>Повний лог виконання</summary>

```text
........................................................................ [ 21%]
........................................................................ [ 43%]
........................................................................ [ 65%]
........................................................................ [ 86%]
............................................                             [100%]
============================== warnings summary ===============================
..\AppData\Local\Temp\sim-marko-lr3-hum04\venv\Lib\site-packages\fastapi\testclient.py:1
  C:\Users\drmak\AppData\Local\Temp\sim-marko-lr3-hum04\venv\Lib\site-packages\fastapi\testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
    from starlette.testclient import TestClient as TestClient  # noqa

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
332 passed, 1 warning in 117.85s (0:01:57)

```

</details>


### hum04-ruff.txt

SHA-256 оригінального файлу: AF352A86840AD0AF3D37EA0D9197F868363A6DAC6B1C2EF5D2722F6B41D2D9AF

<details>
<summary>Повний лог виконання</summary>

```text
All checks passed!

```

</details>
