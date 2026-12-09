# LR3-INT-08 · Статичне рев’ю AI-тестів

## Мета, методика та джерела

Оракули звірено з requirements §4.1, §6.1.2/4/6, PT-13 та API §3, API-05/06/07/15/16, TX-06/09. Architecture §5/6, реалізацію, traceability, матрицю прогалин та T0 використано для перевірки сумісності й меж доказу. Застосовано статичні перевірки internship-slice v1 для M03, M04 і M07. [Вимоги](requirements.md) · [API](api-contract.md) · [Архітектура](architecture.md) · [Трасування](traceability.csv) · [Матриця](../reports/lr3/test-gap-matrix.csv)

## Baseline і цілісність

- lab03/integration, HEAD та локальний origin/lab03/integration — e87d7e6caa1b39f4751fd9d3307f2324110cd5fe.
- R0 / lab02-implemented — 26bb87039ccc0529627d6f0fb502fd52b35c148c.
- App tree — 593c7eb31d8de32b0cc14677112a3d8814f166cb. T0 tree — c7d728937eb8cb06abe3ffb03a7c692b6775c654.
- Skill v1 — 4fd42d5054321bf78ad4a139c9b3d6457a3c3706.
- SHA-256 lock — c5b31b1f597d3e294294a8c659fcffd523e06709b81a2ee8217b4e199ec0064d.
- Історичний T0: 328 collected / 328 passed, line 95.05386875612145%, branch 81.32780082987551%. [Початкові вимірювання](lr3-baseline-results.md)

Python subprocess.check_output отримав оригінальні байти Git blobs після вузького дозволу на читання: штатний запуск повернув Access is denied. Три маніфести, дев’ять baseline-файлів і три AI-файли збіглися побайтно з HEAD; SHA-256 відповідають маніфестам та очікуванням. Git show --format= --check HEAD: exit 0. Виняток -blank-at-eol застосовується тільки до t-ai-draft.txt і зберігає Markdown hard breaks. Для обох промптів діє cr-at-eol без цього винятку. [Чернетка](../reports/lr3/t-ai-draft.txt) · [Маніфест чернетки](../reports/lr3/t-ai-draft-sha256.txt) · [Маніфест промптів](../reports/lr3/t-ai-prompts-sha256.txt) · [Git attributes](../reports/lr3/.gitattributes)

## AI-01 · Атомарність відхиленого Profile PATCH

**FR-05, AC-01.2/01.3, TR-0007/0008, профільна частина TR-0262.** API-05/06, PT-13 і requirements §6.1.4 дозволяють початкові null для full_name, academic_group і phone_number. Телефон із чернетки має плюс і 12 ASCII-цифр, що вкладається в 7–15. Після merge бракує імені й групи. Нормативний результат — 422 та верхньорівневий code PROFILE_INCOMPLETE. app/api/profile.py:69,121–140 відділяє валідацію поля від помилки результуючого профілю; app/services/profile.py:34–50 ставить guard перед UPDATE. Тест фіксує code, а не повний envelope з message.

profile_app повертає client, path, wall, clock; register(client) створює Student. PROFILE, timedelta і read_transaction уже імпортовано або визначено. app/data/db.py:24,220 підтверджує student_profile, student_id і sqlite3.Row для dict(row). Один Signup у свіжій БД пояснює len == 1. Два GET перевіряють публічну проєкцію. Знімок усіх стовпців включає nullable поля, lists, student_id, created_at та updated_at. Крок wall на секунду просуває і fixture monotonic, тому неправомірний запис нового timestamp спостережуваний. Знімок обмежений student_profile. [T0 Profile](../tests/api/test_profile.py) · [SQLite](../app/data/db.py)

test_initial_profile_patch_omission_and_clear відхиляє null phone та переходить до успішного PATCH; test_invalid_patch_is_atomic перевіряє VALIDATION_ERROR після заповнення профілю; test_write_failure_rolls_back ін’єктує помилку UPDATE. Новий випадок додає ненульовий валідний телефон і негайну звірку GET/SQLite після відмови на merge. TR-0262 залишається частковим без Create Application у тому самому сценарії. Успішне збереження AC-01.3 і UI field errors AC-01.2 мають окремі оракули.

## AI-02 · Точний U+0027

**FR-16/18, AC-07.1/07.10, TR-0044/0053.** Requirements §6.1.2/6 та API §3, API-15/16 дозволяють title до 150 символів і визначають trim та збереження відображуваного тексту. У назві немає крайніх пробілів, а заміна прямого апострофа не передбачена. POST 201 із Draft, owner GET 200 з тим самим internship_id та точна рівність title в обох відповідях і SQLite утворюють цільовий оракул.

management повертає client, path, wall; register типово створює Company Representative. FULL валідний для Draft, минула дата не блокує створення Draft, а об’єднання словників не змінює FULL. URL і read_transaction наявні. app/api/internships.py:72 визначає нормалізацію, app/data/internships.py:71 — запис, app/data/db.py:59 — internship.id/title. SELECT використовує прив’язаний ID та перевіряє, що fetchone() повернув рядок. [T0 Internship](../tests/api/test_internships.py) · [Data](../app/data/internships.py)

test_draft_creation_and_exact_owner_projection вже має випадок зі звичайною назвою та ширшою проєкцією. Новий тест додає лише точність U+0027. Матриця прогалин згадує обидві назви й окремі ID, а промпт вимагає одну Draft із U+0027. Для вузької перевірки апострофа звичайна назва вже представлена в T0. Перевірка не встановлює всі allowed_actions, ownership межі, історію створення, UI або захист від SQL injection.

## AI-03 · Ізольований direction

**FR-07, AC-03.2, TR-0018.** CatalogueQuery у API §3.1 прямо вимагає trim/casefold exact match. Обидва Unicode-напрями допустимі за §6.1.6 і коротші за 150 code points. STRASSE збігається зі Straße через casefold, а довший напрям після нормалізації відмінний. Student виконує GET API-07. Контрольний GET 200 із двома точними ID доводить видимість обох записів. Фільтрований GET 200 із єдиним ID відсіює довший напрям без впливу інших умов. Перевіряється потрібне поле картки; порядок нефільтрованого каталогу цим тестом не вимірюється.

catalogue_app повертає client, path, company, student, wall, clock. Чиста tmp_path БД після Signup не має практик; fixture_internship створює валідну Draft і фіксує Published параметризованим UPDATE у транзакції. Це підготовка даних для читання, а не доказ модерації або історії. app/api/internships.py:457–470 нормалізує query, app/services/internships.py:113 порівнює direction. [T0 Catalogue](../tests/api/test_catalogue.py) · [Service](../app/services/internships.py)

test_all_filters_intersect_and_reset_keeps_catalogue_order вже містить Unicode і довший напрям у AND-комбінації. AI-03 перевіряє direction ізольовано. tests/unit/test_catalogue_predicates.py охоплює company_id і work_format. Достатність сукупного доказу TR-0018 оцінити після виконання та людського приймання.

## Дублювання та потенційні недоліки

Імена трьох функцій у tests/ відсутні. Fixtures використовують окремі tmp_path БД, локальний TestClient та узгоджені wall і monotonic. Не потрібні додаткові imports, зовнішній сервер, LLM або порядок тестів. Email-валідація без DNS (app/security.py:36). Статичний огляд не виявив конфлікту оракула з R0 чи обов’язкової правки. У разі майбутнього підтвердження baseline-дефекту зберегти failing evidence, виправити код окремим комітом, повторно визначити R0 і повторити початкові вимірювання з оригінальним T0 до мутацій.

## Рекомендації, прогалини та людські рішення

Для AI-01, AI-02 і AI-03 — **RECOMMEND ACCEPTED** без змін у заявлених межах. Тавдгірідзе Давид повідомив власні рішення 09.12.2026: **3 ACCEPTED, 0 MODIFIED, 0 REJECTED, 0 PENDING**. Усі три тести — **PASS** за цільовим прогоном (3/3) і повною регресією T0+AI (331/331). Нуль MODIFIED і REJECTED відображає фактичні рішення рев’ю: для трьох запропонованих сценаріїв змін не вимагалося.

- AI-01: прийнято snapshot таблиці student_profile. TR-0262 потребує окремої перевірки створення Application.
- AI-02: для цього тесту достатньо одного Draft із U+0027. Кваліфікація M3 окремо зберігає контроль із двома назвами відповідно до початкової картки. Повне покриття AC-07.1 і AC-07.10 цим тестом не встановлюється.
- AI-03: Published helper погоджено як передумову перевірки каталогу. Життєвий цикл публікації поза цим сценарієм. Достатність TR-0018 оцінити після виконання.

Перед G6 окремо розглянути всі 22 PARTIAL AC-поверхні. SHA-256 доказу: e34d2bec9114bba0131e8a2002e9b373c6e93b9452373d0c727c5a2beb6d2e29. Повідомлення передано Codex для документування. Незалежної автентифікації особи та доступу до оригінального чату не було. [Дослівне рішення](../reports/lr3/t-ai-human-review.txt) · [Реєстр](../reports/lr3/t-ai-review.csv) · [Аналіз прогалин](lr3-test-gap-analysis.md)

## Наступна інтеграція та обмеження

Після окремого дозволу інтегрувати прийняті функції, зберегти первинний артефакт, виконати цільові тести та регресію. Статичний огляд не встановлює результатів виконання й не є людським або викладацьким прийманням. T1 ще не сформовано. Mutation score — NOT MEASURED.

**LR3-INT-08 — EXECUTION VERIFIED — READY FOR ACCEPTANCE.** G1–G4 CLOSED, G5 OPEN, G6–G10 OPEN.

[Докази виконання](lr3-ai-test-results.md)
