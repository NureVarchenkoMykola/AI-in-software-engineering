# INT-06 · інтеграційний аудит 16.12.2026

Координатор підтвердив завершення командних завдань та незалежних рев’ю й дозволив freeze за успішних перевірок. Джерела нижче розрізняють рішення GitHub, рев’ю в сесії та Git-метадані. Попередні позначки PENDING у персональних звітах відображають час їх створення.

| PR | Автор PR | HEAD | Merge у lab04/integration | Перевірка |
|---|---|---|---|---|
| [№14](https://github.com/NureVarchenkoMykola/AI-in-software-engineering/pull/14) | NureMaksymenkoMarko | 5b4c9bd8daefc179d746433c454a9025e8bebf4c | 557fa62034959f73712a22c4b95e786b1ce71859 | Олександр · APPROVED |
| [№15](https://github.com/NureVarchenkoMykola/AI-in-software-engineering/pull/15) | NureVarchenkoMykola | f4586ee77841990faad010891e4e97bce5860b00 | 4490c28c4e5c227f109c1c95db3b22ea7a1676d2 | Давид · R1, два зауваження |
| [№16](https://github.com/NureVarchenkoMykola/AI-in-software-engineering/pull/16) | NureVarchenkoMykola | ef1dc380d6a702cafea9a3f4c20461764cc4acd9 | c694fa585bccde87321428b76e872f858b975878 | Давид · R2, зауваження закрито |
| [№17](https://github.com/NureVarchenkoMykola/AI-in-software-engineering/pull/17) | NureTymbotaHlib | 52f61a3b060b7b49e915b4ce64a3ae373cd2b825 | b1a6c0d743d279573babdfc81ca35ecc3520fa7f | Микола · APPROVED |
| [№18](https://github.com/NureVarchenkoMykola/AI-in-software-engineering/pull/18) | NureZaporozhetsOleksandr | a9247a1935a4e73f249bd4e2d7c1832a7d3ce9f0 | 137076faf5f1a22f61db54944eb59937b980257c | Гліб · CHANGES_REQUESTED → APPROVED |

GitHub підтверджує merged для всіх п’яти. Кожний HEAD є другим батьком відповідного merge, кожний merge входить у b1a6c0d. Усі HEAD походять від lab04-team-baseline. Давид (NureTavdhiridzeDavyd) виконав злиття у порядку 15, 16, 18, 14, 17. Не змінювали історію. Попередні сім тегів звірено з початковими SHA локально й на origin.

- [Марко](lr4-review-provider.md) · Git Marko Maksymenko. Окремо перевірив реалізацію агента Давида, обидва шляхи, M15-SEM, 4096/4097 байтів, відсутність retry, fallback і копію карток у trace. Додав 19 випадків. Олександр повторив 133 перевірки, відзначив форматування. Під час інтеграції застосовано Ruff format лише до tests/unit/test_triage_provider.py. Порівняння ast.dump до і після підтвердило ідентичність AST.
- [Микола](lr4-review-api.md) · Git Mykola Varchenko. Перевірив API-27, RBAC, ownership, read-only та проєкцію OpenAPI. У R1 перевірено 12 комбінацій transport та доступу. R15-01 закрито тестами base/agent на 24 години мінус 1 мкс і точно 24 години, 401 AUTH_REQUIRED, 0 спроб, незмінність дев’яти таблиць. R15-02 закрито форматуванням. У R2 пройшли 56 випадків. Для №15–16 джерела приймання — попередні перевірки в сесії Давида, §13 звіту, фактичні злиття і підтвердження координатора. GitHub не повернув окремих submitted reviews для цих двох PR.
- [Олександр](lr4-review-rules.md) · власник PR №18 NureZaporozhetsOleksandr. Git author і committer для 6bc6584, 6c55628, a9247a1 — Codex. Персональна атрибуція через PR, авторський коментар та заяву координатора. Git-метадані окремо не посвідчують особу. Перевірено заперечення, межі речень, Unicode, порядок 24 перестановок, ключ «базу». Гліб виявив конфлікт між згадкою посібника і збоєм SQL. Після виправлення a9247a1 повторив 97 тестів і схвалив. У первинному звіті описано попередню невдалу спробу публікації.
- [Гліб](lr4-review-evaluation.md) · Git Hlib Tymbota. Незалежний [ручний розрахунок](lr4-independent-metrics.md), ізоляція еталонів, відмова guard до читання даних, збереження попередніх результатів. На шести синтетичних записах category і priority по 4/6, joint 2/6, Hit@2 3/6, macro-F1 59/120. Микола схвалив №17.
- Давид · Git Tavdhiridze Davyd на базовій реалізації. Архітектура, тріаж, обмежений агент, оцінювач, QA, аудит та координація. Незалежну перевірку агентної реалізації описано в №14.

## Межі експерименту

За історією після командного тегу, diff і звітами зміни правил походять із DEV та синтетичних регресій. Немає ознак налаштування за TEST. Git не фіксує всі позарепозиторні дії. SHA-256 обох датасетів відповідають [початковим](../reports/lr4/int06-history-audit.txt), зміни картки стосуються лише ключа пошуку. Код prompts, scripts, історичний тест OpenAPI та lock від командного тегу незмінні. Схема БД від ЛР3 незмінна.

План зберігає оригінал TRI-03 і чотири локальні варіанти frontend/low, A1 із семантично помилковим mock, A2 із зайвим полем, A3 із приватним синтетичним маркером, A4 зі звіркою стану. Для пар TRI-03 має finish, TRI-13 має lookup_card C-ACCOUNT → finish. Лише синтетичні fixtures перевіряли ці шляхи. Фінальні контрольні запуски не проводилися.

[Протокол інтеграції](../reports/lr4/int06-final.md) · [Реєстр](lr4-findings-registry.md) · [Freeze](lr4-freeze-checklist.md)
