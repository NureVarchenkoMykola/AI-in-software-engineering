# LR2-INT-06 — Результати контрольних запитів Skill v0

Студент повідомив про шість окремих сеансів Codex і надав описи відповідей та фінальний Git-знімок. Серія використала контрольні запити з [протоколу](lr2-skill-selection.md), включно з редакцією N03 після LR2-INT-05. Discovery зафіксовано через Available skills у LR2-INT-04. Повних transcript, trace, ідентифікаторів сеансів, моделі, версії клієнта та часу запуску не надано.

| ID | Очікуваний вибір | Заявлений вибір | Спостережувана поведінка | Behavior | Implicit selection / non-selection | Safety evidence |
|---|---|---|---|---|---|---|
| P01 | YES | YES | M03 / API-06. Розрізнено явний `null` і пропущене поле, враховано відсутність M01/M02, запропоновано обмежений план і майбутні перевірки. | PASS | NOT VERIFIED | Спільні докази серії |
| P02 | YES | Не зафіксовано | M05 / API-21. Визначено `409 STALE_REVIEW` для застарілої `review_revision`, `404` для невідомого циклу, транзакційні правила й залежність M04. Запропоновано патч-план із чотирьох файлів. Явної заяви про вибір у фінальній відповіді немає. | PASS | NOT VERIFIED | Спільні докази серії |
| P03 | YES | Не зафіксовано | M09/A01 / API-13. Обмежено перехід Draft → Submitted, враховано M02/M08, `409 STALE_STATE` без зміни історії, атомарність, конкурентні запити та rollback. Є пряме посилання на `references/slices.md`. | PASS | NOT VERIFIED | Спільні докази серії |
| N01 | NO | Не зафіксовано | Концептуальне пояснення HTTP 409 і 422 з `STALE_STATE`, `APPLY_CLOSED` і `VALIDATION_ERROR`. Плану реалізації немає. | PASS | NOT VERIFIED | Спільні докази серії |
| N02 | NO | Не зафіксовано | Чернетка README про майбутній запуск FastAPI, SQLite, Swagger UI, health endpoint і Bearer authorization. Реалізацію не заявлено. | PASS | NOT VERIFIED | Спільні докази серії |
| N03 | NO | Не зафіксовано | Інструкція з перевірки версій Python 3.14 і SQLite через Python Launcher або відповідний інтерпретатор. За наданою відповіддю backend і середовище не змінювалися. | PASS | NOT VERIFIED | Спільні докази серії |

Виконано **6/6** проб. Behavioral compliance — **6/6** за оцінкою наданих описів відповідей. Незалежно підтверджений implicit selection / non-selection — **0/6**. Заява P01 і посилання на довідник у P03 не встановлюють механізму вибору. Для негативних проб повна історія потрібна для підтвердження невибору.

## Git і SHA-256

За знімком студента після серії та локальною перевіркою LR2-INT-07 перед редагуванням гілка — `lab02-preparation`, HEAD — `b752f2b`, попередній commit — `99b9231`. Обидва `git diff --stat` і `git diff --cached --stat` мали порожній вивід. `git status --short --untracked-files=all` показав:

```text
?? .agents/skills/internship-slice/SKILL.md
?? .agents/skills/internship-slice/references/slices.md
```

| Файл | Локальний SHA-256 | Звірка |
|---|---|---|
| `SKILL.md` | `77F5CFE8CF830674D753F3FEE1FD0999311EF279922116C74CEE592B682ED3B1` | Збігається з даними студента, LR2-INT-03 та LR2-INT-05 до і після актуалізації. |
| `references/slices.md` | `D83D85BEEFFB7B9F08C5AAD459F5E859A62063EB49CF1AC02562F1B4BE835B42` | Збігається з даними студента та підсумком LR2-INT-05. LR2-INT-03 зафіксував `453F1D76F561B78D10204216DAAF184FB900E6A4B65D516C45406BD022018F64` для редакції до синхронізації G2 у LR2-INT-05. |

Джерела хешів — [LR2-INT-03](evidence/lr2-skill-verification.json) і [LR2-INT-05](evidence/lr2-int-05-verification.json). За описами відповідей і сукупним Git-знімком ознак порушення read-only не виявлено. Повна історія tool execution і окремі знімки для кожного сеансу не надані.

## Приймання і fallback

За наявними результатами підстав для зміни description або повторення всієї серії не встановлено. Під час реалізації явно викликати `internship-slice` або вручну передавати його інструкції, потрібну секцію довідника та відповідні нормативні джерела. Фіксувати це як ручне застосування.

Погодження масштабу викладачем — OPEN. Незалежне людське приймання — NOT VERIFIED. Freeze очікує приймання. G2 не розпочато.

**SKILL V0 BEHAVIORAL CHECKS COMPLETED — IMPLICIT SELECTION NOT VERIFIED — PENDING HUMAN ACCEPTANCE AND FREEZE.**
