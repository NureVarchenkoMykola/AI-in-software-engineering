# LR3 — Мутаційний експеримент M3

Виконавець: Максименко Марко
Дата: 13.12.2026
Статус: READY FOR INDEPENDENT REVIEW

## 1. Ідентифікація артефактів

R0: 26bb87039ccc0529627d6f0fb502fd52b35c148c
Frozen T1: cdc855d527b829d3e01126769b393fabdd6f7daa
M3: 4731481284e323f5205e251ccfc81af618f7c5b2
M3-fixed: ab464ddb922145d7b4b2a8bcebd2acb173d0d0a2

R0 app tree: 593c7eb31d8de32b0cc14677112a3d8814f166cb
M3 app tree: 44c70a8b0516b115d99a0b55510018099e6aa002
M3-fixed app tree: 593c7eb31d8de32b0cc14677112a3d8814f166cb
T0 tests tree: c7d728937eb8cb06abe3ffb03a7c692b6775c654
T1 tests tree: 468be5ca1035c9b2e80e5bcedcf259b35ffc42fd

## 2. Мета та трасування

FR16, FR18, AC07.1, AC07.10.
TR0044, TR0053, API-15, API-16.

Перевірити здатність T0 і T1 виявляти спотворення
ASCII-апострофа під час створення чернетки стажування.

Мутація ізольована у функції insert_draft()
файлу app/data/internships.py.

SQL-параметризацію збережено.
Тестові набори не змінювалися.

## 3. Середовище

Windows 11 AMD64.
Python 3.14.5.
SQLite 3.50.4.
pytest 9.2.0.
Ruff 0.17.6.
Bandit 1.9.4.
39 залежностей відповідають затвердженому lock-файлу.

Lock SHA-256:
c5b31b1f597d3e294294a8c659fcffd523e06709b81a2ee8217b4e199ec0064d

Усі основні запуски виконано послідовно
в одному локальному віртуальному середовищі.

## 4. Кваліфікація

R0: PASS, exit 0.
M3: PASS, exit 0.
M3-fixed: PASS, exit 0.

Контрольна назва Backend Internship не змінюється.

Для O'Brien Internship:

R0: U+0027 у POST, GET та SQLite.
M3: U+2019 у POST, GET та SQLite.
M3-fixed: U+0027 у POST, GET та SQLite.

POST: HTTP 201.
GET: HTTP 200.
Статус: Draft.

## 5. Експериментальна матриця

| Версія | Набір | Collected | Passed | Failed | Exit | Pytest s | Wall s |
|---|---|---:|---:|---:|---:|---:|---:|
| R0 | T0 | 328 | 328 | 0 | 0 | 124.54 | 132.07 |
| R0 | T1 initial | 354 | 353 | 1 | 1 | 125.32 | 132.25 |
| R0 | T1 retry | 354 | 354 | 0 | 0 | 133.57 | 140.14 |
| M3 | T0 | 328 | 328 | 0 | 0 | 113.81 | 120.03 |
| M3 | T1 | 354 | 353 | 1 | 1 | 126.08 | 133.02 |

У кожному повному запуску: 1 warning.
Колекції T0: 328 ідентичних node IDs.
Колекції T1: 354 ідентичних node IDs.

M3/T0: SURVIVED.
M3/T1: KILLED.

Локальний mutation score для M3:
T0: 0/1 = 0%.
T1: 1/1 = 100%.

Це результат лише M3, а не всієї командної матриці.

## 6. Цільовий oracle

tests/api/test_internships.py::test_draft_title_preserves_ascii_apostrophe_in_response_and_storage

R0: PASS, exit 0, 0.83 s.
M3: FAIL, exit 1, 0.91 s.

AssertionError у рядку 220:
draft["title"] != title.

Очікується U+0027, фактично отримано U+2019.
Падіння відтворено окремим цільовим запуском.

## 7. Fail-Fix-Pass

M3-fixed відновлює вихідну реалізацію R0.
Дерево app повністю збігається з R0.

| Запуск | Passed | Failed | Exit | Pytest s |
|---|---:|---:|---:|---:|
| Target fixed 1 | 1 | 0 | 0 | 0.94 |
| Full fixed 1 | 353 | 1 | 1 | 117.16 |
| Target fixed 2 | 1 | 0 | 0 | 0.65 |
| Full fixed 2 | 354 | 0 | 0 | 116.87 |
| Target fixed 3 | 1 | 0 | 0 | 0.67 |
| Full fixed 3 | 354 | 0 | 0 | 117.82 |

Два послідовні успішні цикли:
target-fixed-2 + full-fixed-2;
target-fixed-3 + full-fixed-3.

Ruff E4,E7,E9,F,I: PASS, exit 0.

## 8. Обмеження та відхилення

Первинний R0/T1:
test_ct05_effects_in_both_history_tables[submit-first]
HTTP 500 замість 201 на етапі створення Draft.
Три повторні цільові запуски: PASS.
Повторний повний запуск: 354/354 PASS.

Full fixed 1:
test_rbac_authenticates_all_product_roles_and_denies_wrong_roles[Moderator-403]
HTTP 500 замість 403.
Три повторні цільові запуски: PASS.
Два наступні повні запуски: 354/354 PASS.

Першопричини обох нецільових падінь не встановлено.
Усі первинні результати та повторні запуски збережено.
Нестабільність не приховується.

Адаптації Evidence Runner:
1. Використання канонічної копії lock-файлу
   через CRLF у Windows.
2. Перевірка app.main.__file__ замість app.__file__
   через namespace package.
3. Помилки Resolve-Path зроблено термінальними.

Первинні control-r0 та control-mutation не є
валідними доказами кваліфікації через помилку
перевірки імпорту. Використано verified-запуски.

StarletteDeprecationWarning задокументовано.
Залежності не змінювалися.

## 9. Публікація та незалежне приймання

M3: lab03/mutation-m3.
M3-fixed: lab03/mutation-m3-fixed.

Локальні та віддалені SHA збігаються.

Мутаційні гілки не призначені для злиття
в основну гілку застосунку.

Незалежний Bandit: виконавець Тимбота Гліб.
Рішення щодо незалежного приймання: PENDING.

## 10. Використання ШІ

ШІ використано для підготовки команд,
контрольного скрипту, адаптації Evidence Runner,
аналізу результатів та чернетки звіту.

Наведені результати отримано з локальних запусків.
Незалежне приймання не підміняється оцінкою ШІ.

## 11. Висновок

T0 не виявив кваліфікований дефект M3.
T1 виявив дефект, цільове падіння відтворено.
M3-fixed відновлює поведінку R0.

Fail-Fix-Pass підтверджено з урахуванням
задокументованих нецільових падінь.

Рекомендовано незалежне приймання
з документованими обмеженнями.
