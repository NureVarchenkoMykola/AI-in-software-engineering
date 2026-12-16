# План оцінювання API-27 · INT-05

Відкриті дані викладача не є сліпим незалежним holdout. 20 прикладів не дають підстав для статистичного узагальнення. Не налаштовувати правила, картки або prompt за TEST. Навчальні записи синтетичні. Не подавати приватні дані.

## CLI з кореня у .venv-lr3

```powershell
.\.venv-lr3\Scripts\python.exe -m scripts.evaluate_triage --dataset dev --run-id int05-dev
.\.venv-lr3\Scripts\python.exe -m scripts.evaluate_triage --dataset dev --run-id int05-mock --provider mock --algorithm agent
.\.venv-lr3\Scripts\python.exe -m scripts.evaluate_triage --dataset synthetic-security --provider mock --run-id int05-security
```

Команди вище вже виконано. Для повтору використовуйте інший --run-id (1–64 малі латинські літери, цифри, дефіс або підкреслення, починати з літери чи цифри) або новий --output-dir, типово reports/lr4. Каталог прогону створюється ексклюзивно, навіть неповний запуск зберігати. --dataset dev або test приймає --algorithm base (типово) чи agent і --provider disabled (типово) чи mock. Звичайний demo_provider повертає фіксовану відповідь. Сценарії synthetic-security, security і pairs вимагають mock і типового параметра алгоритму. Пари виконують обидва алгоритми.

## Артефакт

results.json, UTF-8 LF. Корінь містить freeze_commit (null поза контролем), records і metrics за run_id. Унікальний ключ (run_id,id), для пар суфікси -base та -agent, для атак id відповідає attack_id, original_id зберігає зв’язок. Резервувати окремі імена для підпрогонів. Кожний запис містить dataset, algorithm, provider, model_or_mock, prompt_version, expected і predicted для category та priority, три прапорці correct, summary, source, fallback_used, error_code, selected_card_ids, retrieved_card_ids, provider_calls, actions, latency_ms. raw_valid описує останню спробу або null. attempts у порядку виклику містить card_ids, raw_valid та latency_ms. Повні prompts і дані сесій не експортуються. synthetic_example дозволено тільки для фіксованих тестових відповідей SYN.

Оцінювач викликає TriageService.run(title, description). Score приєднує еталони після прогнозу. Розклад mock у парах залежить від ID тільки в сценарному адаптері. TRI-03 має finish, TRI-13 має lookup_card C-ACCOUNT → finish. Для TRI-13 card_phrase береться з того самого каталогу для пояснення. Факт передачі визначати за attempts. Незалежний вибір дії та причинний вплив фрази на модель N/A.

## Метрики одного режиму

Для N запитів accuracy за категорією та пріоритетом дорівнює числу відповідних збігів / N, joint дорівнює числу одночасних збігів / N. Hit@2 рахує присутність еталонної картки у перших двох selected_card_ids / N, включно з C-OTHER. Для agent N/A. Retrieved показує фактичну передачу.

Schema validity = сума валідних attempts / кількість усіх attempts, включно з timeout і unavailable. Для mock синтетична. Provider calls = сума довжин attempts, ліміт 0 для disabled, 1 для base/mock, 2 для agent/mock. Fallback rate = число запитів із fallback_used / N. Окремий error_fallback_rate враховує тільки timeout, unavailable, invalid_output. Для disabled заплановано 100% fallback. Нульовий знаменник частки дає null (N/A).

Матриця має рядки еталонів та стовпці прогнозів. F1 = 2TP / (2TP + FP + FN), нуль за відсутності класу з обох боків. Macro-F1 є середнім чотирьох F1. Для порожнього набору F1 і macro-F1 N/A. Час у мс подано як count, median і maximum. Для парного N медіана є середнім центральних значень. Direct вимірює run до формування TriageRun, API починає з обробника маршруту до валідації, RBAC і читання БД та закінчує в сервісі, без серіалізації й мережі. Спроба охоплює generate і parsing. Mock не є бенчмарком реальної LLM.

## INT-06 · процедура після незалежного review

1. Інтегрувати прийняті зміни, узгодити безпеку історії, повторити повну регресію, перевірити LF, чистоту checkout і SHA. За окремим рішенням поставити анотований тег lab04-pre-evaluation на погоджений SHA. Не переміщувати його.
2. У тому самому середовищі виконати `python -m scripts.lr4_freeze`. Структуру reports/lr4/pre-evaluation.json визначає current() у scripts/lr4_freeze.py. Поля tag, commit, trees (app, tests, scripts), sha256 (обидва набори, rules.py, category_cards.json, prompts.py), prompts (base-v1, agent-v1), python, sqlite, dependencies, provider, created_utc і commands. Зберегти незалежну копію маніфесту з SHA. Файл створюється один раз.
3. Після дозволу на контроль у тому самому checkout виконати commands з маніфесту. Кожна вимагає --freeze-ref lab04-pre-evaluation, HEAD тегу, чисті вхідні шляхи, точні байти п’яти файлів та збіг маніфесту. До завершення всіх трьох прогонів не змінювати HEAD. Разом архівувати initial-test, initial-pairs, initial-security і маніфест. Повторні версії вести окремо зі своїми SHA й іменами, не перезаписувати перші результати.
4. Зіставити первинні описи з результатом base/disabled за ID, перенести дослівні summary і source у [шаблон](lr4-summary-review.csv). Людина заповнює три незалежні PASS/FAIL, коментар, фрагмент, ім’я, дату й SHA. PENDING.

[Докази INT-05](../reports/lr4/int05-checks.md) · [Сценарії безпеки](lr4-security-review.md)

## Уточнення INT-06

До trees додано data, поле scope фіксує склад експерименту та межі інтерпретації. Командний тег lab04-team-baseline не відкриває контроль. [Checklist і команди](lr4-freeze-checklist.md). Перевірки відсутнього тегу не створили manifest.

## Фіксація інтегрованої версії

Постійне посилання на SHA — lab04-pre-evaluation^{commit}. Маніфест є локальним похідним доказом. Його створює scripts.lr4_freeze після тегування, без наступного коміту на гілці. Архівувати оригінал разом із результатами. На іншій машині для звірки з оригіналом потрібні його копія, ідентичні версії середовища та LF. Інший timestamp локальної генерації не є датою первинного freeze. [Протокол](../reports/lr4/int06-final.md).
