# LR3 — Final security evidence: Bandit and Ruff

Дата: 2026-12-13. Учасник: Тимбота Гліб. Матеріали підготовлено за допомогою Codex. Це фактичний технічний звіт; особисте приймання Глібом і людське рев'ю координатора не підміняються результатом агента.

## Підстава та точні версії

Координатор офіційно закрив G5/G6 і дозволив незалежні експерименти. [Frozen instruction](https://github.com/NureVarchenkoMykola/AI-in-software-engineering/blob/cdc855d527b829d3e01126769b393fabdd6f7daa/docs/lr3-mutation-execution.md). Evidence-гілка `lab03/security-final` створена від `lab03/final-report`, base `a5d58a99bafd7336a8b00a632c2d8c4803e8111a`.

- R0: `26bb87039ccc0529627d6f0fb502fd52b35c148c`, app tree `593c7eb31d8de32b0cc14677112a3d8814f166cb`.
- M3: `4731481284e323f5205e251ccfc81af618f7c5b2`, app tree `44c70a8b0516b115d99a0b55510018099e6aa002`.
- M3-fixed: `ab464ddb922145d7b4b2a8bcebd2acb173d0d0a2`, app tree дорівнює R0.
- Frozen T1: `cdc855d527b829d3e01126769b393fabdd6f7daa`, tests tree `468be5ca1035c9b2e80e5bcedcf259b35ffc42fd`.
- Annotated tag `lab03-t1-frozen`: object `1c9ad60d6c755d5dcdd09ec92b32d36b633f5b9a`, peeled commit дорівнює Frozen T1.
- Evidence Марка: `2440b5f8a9dee635b68aa8801ad1691effbc75c0`, [PR #11](https://github.com/NureVarchenkoMykola/AI-in-software-engineering/pull/11).

Parent M3 = R0; parent fixed = M3. Обидва patch змінюють тільки `app/data/internships.py`. Fixed app tree повністю дорівнює R0; T0/T1 не змінювалися. Подробиці: `source-verification.json`, `m3.patch`, `m3-fixed.patch`.

## Локальне середовище

Python 3.14.5, SQLite 3.53.1, macOS-26.7.3-arm64-arm-64bit-Mach-O, arm64. Всі 39 пакетів відповідають canonical lock SHA-256 `c5b31b1f597d3e294294a8c659fcffd523e06709b81a2ee8217b4e199ec0064d`; pip check PASS. Bandit 1.9.4, Ruff 0.17.6, pytest 9.2.0.

Використано нове ізольоване virtualenv зі stdlib Python 3.14.5: попереднє локальне середовище мало відсутню stdlib і не використовувалося. Bootstrap provenance UV wheel із PyPI з перевіреною SHA-256 — `bootstrap.json`. Відмінності від Windows-середовища Марка: OS/архітектура та SQLite; не порівнюємо час між хостами. Всі власні jobs виконано послідовно одним interpreter, з однаковими пакетами і командами для відповідних поверхонь.

`app` є namespace package; import origin перевірено через `app.main.__file__`, а не `app.__file__`. Runner перед кожним job звіряє `app/` і `tests/` з заявленими source SHA, відсутність untracked sources, фактичний import origin; в metadata записано обидва SHA/tree, command, interpreter, UTC start, duration та exit code. Synthetic DB використовує tmp_path/TemporaryDirectory; кваліфікаційний контроль виконує штатний startup з DELETE journal mode. Сканування не змінює SQLite або джерела застосунку.

## Незалежне локальне підтвердження

| run | result | exit |
| --- | --- | --- |
| r0-t0 | 328 passed, 2 warnings in 127.60s (0:02:07) | 0 |
| r0-t1 | 354 passed, 2 warnings in 142.93s (0:02:22) | 0 |
| control-r0 | QUALIFICATION PASS | 0 |
| control-m3 | QUALIFICATION PASS | 0 |
| control-m3-fixed | QUALIFICATION PASS | 0 |
| ruff-frozen-t1 | All checks passed! | 0 |
| ruff-m3-fixed-t1 | All checks passed! | 0 |

Колекції T0/T1 локально дорівнюють не лише за кількістю, а й за кожним повним node ID колекціям Марка: 328/354. Прогони R0 baseline отримані локально; віддалені timing/pytest результати не видані за власні.

На трьох незалежних checkout повторено оригінальний control.py Марка без змін. Звичайна назва не змінюється. Для O'Brien Internship POST 201, owner GET 200 і SQLite повертають U+0027 на R0/fixed та U+2019 на M3; ID узгоджені, статус Draft. Оригінал скрипту та його source hash збережено. Це кваліфікація вже опублікованих Git objects; новий мутаційний код не створювався.

У локальному pytest збережені warnings: StarletteDeprecationWarning і PytestCacheWarning через недоступний для запису ignored cache в checkout. Вони не є test failures; колекції та assertions пройшли. Пакети/код не змінювались для усунення warnings. Докладні логи та metadata дозволяють відрізнити warnings від відмов.

## Порівняльний Bandit

Три нові фактичні scans: `python -B -m bandit -r app -f json -o <separate JSON>`, кожен з кореня відповідного exact-source checkout; без nosec, виключень правил чи зміни scope. Stdout, stderr і JSON збережено окремо.

| case | findings | errors | severity_h_m_l | confidence_h_m_l | loc | exit_code |
| --- | --- | --- | --- | --- | --- | --- |
| r0 | 3 | 0 | 0/2/1 | 1/2/0 | 3240 | 1 |
| m3 | 3 | 0 | 0/2/1 | 1/2/0 | 3243 | 1 |
| m3-fixed | 3 | 0 | 0/2/1 | 1/2/0 | 3240 | 1 |

Поля severity/confidence наведені як HIGH/MEDIUM/LOW. Exit 1 тут означає findings; всі JSON валідні й мають errors=[]. Наявність findings не робить scan зірваним. По кожній версії 3 повідомлення стосуються тих самих трьох місць, а не дев'яти різних дефектів.

Нормалізоване порівняння rule ID, relative filename, line, severity, confidence, claim і CWE: delta відносно R0 — {"r0": {"added": 0, "removed": 0}, "m3": {"added": 0, "removed": 0}, "m3-fixed": {"added": 0, "removed": 0}}. `bandit-comparison.json` містить повні normalized observations. LOC M3 змінюється через три додані рядки; це не finding delta.

**Bandit не розрізнив R0 і кваліфікований M3 за повідомленнями.** Це допустимий нульовий результат: мутація змінює символ у назві, зберігаючи parameterized SQL. Відсутність нових findings не доводить відсутність поведінкового дефекту; його доводять qualification і цільовий test oracle.

## Оновлений findings registry

`findings-registry.csv/json` у цьому каталозі та оновлені кореневі registry містять 9 прив'язок: BND-01/02/03 для кожного точного SHA. Це три логічні знаходки на трьох версіях.

- BND-01/BND-02 (B608): факт SQL f-string CONFIRMED, твердження про SQL injection REFUTED у перевірених функціях. `_CANDIDATE_FIELDS` — literal; зовнішні значення передаються bind-параметрами. Source blobs `app/data/applications.py` і `app/services/auth.py` однакові на всіх трьох версіях, тому межі попереднього R0 аналізу збережені. Докази: попередній `../r0-review.md`, його parameter-binding controls, `source-verification.json` та три нові scans.
- BND-03 (B101): assert і його видалення під оптимізацією — підтверджений факт; **NOT VERIFIED як реальна вразливість**. Публічна API-валідація та DB NOT NULL лишаються; обхід або порушення persisted інваріанта не продемонстровано. Оптимізований HTTP signup тут не перевірявся.

Production code не виправлявся, suppressions не додавались. Загальна безпека і повна класифікація BND-03 не заявляються. Приймання findings registry координатором PENDING; precision не обчислюється за незавершеної класифікації.

## Фінальний Ruff

Два фактичні exit-0 прогони `python -B -m ruff check app tests --select E4,E7,E9,F,I`: Frozen T1 + R0 app; Frozen T1 + M3-fixed app. Обидва: All checks passed! Fixed app tree дорівнює R0, тому використано той самий незмінний Frozen T1 checkout із різними перевіреними app_source у paired metadata; restore байтово однакових source-файлів не потрібен.

## Review та межі завершення

За доказами Марка і власною перевіркою: **RECOMMEND ACCEPTED WITH DOCUMENTED LIMITATIONS** для M3. Повне обґрунтування — `m3-independent-review.md`; 99 hashes джерельного пакета перевірено. Первинні нецільові failures у Марка збережені, причини не встановлено; цільовий дефект і відновлення від них відокремлені. Два послідовні target/full fixed цикли 2/3 успішні за evidence SHA.

Власні повні mutation-T0/T1 та repeated full-fixed прогони не повторювались: ці клітинки атрибутовано Марку й перевірено за immutable evidence, а локально повторено R0 T0/T1 та qualification всіх трьох версій. Це незалежний технічний review; особисте приймання висновку M3 Глібом окремо зафіксовано нижче. Закриття G9/G10 цим звітом не заявляється.

Незмінні історичні R0-докази зберігаються у батьківському каталозі. Поточний пакет має власний SHA256SUMS; кореневий manifest оновлено рекурсивно без перезапису історичних raw logs. Мутаційні/fix гілки не зливалися; до документаційної гілки додаються тільки звіти, scripts, metadata та logs. Особисте підтвердження незалежного рецензента Гліба отримано 2026-12-13; приймання Давидом залишається окремою людською дією.


## Особисте підтвердження 2026-12-13

За прямим дорученням користувача збережено [його особисте підтвердження](personal-confirmation.md): M3 прийнято з документованими обмеженнями; власний HUM-05 прийнято, включно з успішним Send після deadline; розуміння пояснення HUM-02 Миколи підтверджено. Переглянутий commit — `72902efe4be364964f93f844ad484f5cea1ddd32`. Текст і джерело підтвердження наведені в окремому записі. Це не новий запуск перевірок, не засвідчення усного захисту й не остаточне рев'ю Давида.
