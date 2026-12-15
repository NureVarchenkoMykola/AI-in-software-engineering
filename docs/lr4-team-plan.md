# ЛР4 · план команди

## INT-06 · TEAM REVIEW REQUIRED

Командна точка старту — lab04-team-baseline. Звірити SHA тегу з протоколом Давида й ancestry origin/lab04/integration. Старі локальні SHA замінено за [таблицею](lr4-history-sanitation.md). Чотири завдання нижче мають пріоритет над архівом. На момент початкової перевірки немає PR до lab04/integration чи віддалених гілок ЛР4. Внески, review та інтеграція PENDING. Рішення й докази вести в [реєстрі](lr4-findings-registry.md).

- [Микола · API і контроль попередніх контрактів](lr4-task-api.md)
- [Олександр · правила і Top-2](lr4-task-rules.md)
- [Марко · провайдер, fallback і M15-SEM](lr4-task-provider.md)
- [Гліб · DEV і оцінювач](lr4-task-evaluation.md)

Давид відповідає за безпеку, QA, приймання реалізованого агента та злиття. Марко перевіряє обидва шляхи. Гліб незалежно відтворює CLI і додає власні тести метрик. Після інтеграції повторити регресію. Незалежний огляд агента Марком PENDING.

### Після надходження PR

Давид перевіряє походження від тегу, авторство, фактичний diff, тести та незалежний review. Для API рецензент Давид, для rules Гліб, provider Олександр, evaluation Микола. Марко перевіряє роботу Давида. Прийняті зміни інтегрувати зі збереженням авторства. Після інтеграції застосувати [checklist](lr4-freeze-checklist.md).

## Архів попередніх розподілів без чинних команд старту

Пропозиція, усі внески та рев’ю PENDING. Гілки lab04/* від спільного погодженого контракту INT-02. До інтеграції модулі перевіряються на фіктивних реалізаціях спільних інтерфейсів. Шляхи в таблиці від кореня, фігурні дужки позначають точний перелік альтернатив.

| Виконавець і гілка | Дозволені файли | Залежність і результат | Доказ для незалежного рецензента |
|---|---|---|---|
| Варченко Микола · lab04/api | docs/{requirements.md,api-contract.md,architecture.md,traceability.csv}, app/{main.py,config.py,api/triage.py,services/triage.py,ai/schemas.py}, tests/api/test_triage.py, README.md, docs/lab-04.md | Погодження FR, далі спільні DTO, HTTP і збірка. AC-T1–T2, 200/401/403/404/422, 0 спроб до доступу | Давид звіряє diff, OpenAPI, HTTP-лог, знімки SQLite |
| Запорожець Олександр · lab04/rules | app/ai/{rules,cards}.py, data/category_cards.json, tests/unit/test_triage_rules.py | DTO, §2 і D01–D04. AC-T3, чотири картки, стабільні нічиї та нуль збігів | Гліб повторює dev-тести, звіряє порядок і SHA карток |
| Максименко Марко · lab04/provider | app/ai/{adapter,prompts,base}.py, tests/unit/test_triage_provider.py, tests/api/test_triage_agent_paths.py | DTO і порт правил. AC-T4, MockLLM, ask, fallback без retry. Після інтеграції незалежно відтворює обидва шляхи агента | Олександр перевіряє таблицю збоїв, лічильники й запис синтетичних prompts |
| Тимбота Гліб · lab04/evaluation | scripts/evaluate_triage.py, tests/unit/test_triage_metrics.py, reports/lr4/{runs.jsonl,metrics.md,summary-review.md,attacks.jsonl,pairs.jsonl} | Формат запису, синтетичні unit-тести до freeze. Після freeze 20 рядків правил, A1–A4, 5 ручних перевірок, 4 парні записи | Микола перераховує метрики за JSONL, звіряє SHA й ізоляцію еталонів |
| Тавдгірідзе Давид · lab04/agent-qa | app/ai/agent.py, tests/unit/test_triage_agent.py, tests/api/{test_triage_safety,test_triage_semantics}.py, .agents/skills/internship-slice/{SKILL.md,references/slices.md}, docs/ai-log.md, reports/lr4/regression.txt | DTO і контракт ask. AC-T5, ізоляція запитів, негативні тести, M15, повний T1 + ЛР4 | Марко перевіряє обидві гілки, рядки actions, відсутність третьої спроби та незмінність БД |

Кожен подає власний SHA, межі diff, команду, stdout, exit, обмеження і розбір однієї помилки або складного випадку колеги. Рецензент повторює перевірку на вказаному SHA і сам фіксує рішення. Власник спільного файла інтегрує наданий матеріал із посиланням на автора. Запис INT-01 передує цьому розподілу.

## INT-02 · фактичний стан

Давид погодив розподіл. Поточна сесія Codex підготувала спільну AI-assisted чернетку контракту, класифікатора, пошуку, DEV та тестів. Це не є особистим внеском Миколи чи Олександра. Усі наведені нижче завдання PENDING.

- Микола перевіряє API-27 за §5, сумісність DTO і nullable Draft, виправляє суперечності та інтегрує HTTP в INT-03 із власними тестами RBAC. Доказ — особистий diff і повторне читання БД.
- Олександр перевіряє негативні формулювання й конфлікти в rules.py на синтетичних прикладах, звіряє картки із §2, додає власні регресійні кейси та обґрунтовані виправлення до freeze.
- Гліб незалежно перераховує бали D01–D04, нічиї та нуль збігів, звіряє JSON. Для scripts/evaluate_triage.py перевіряє розділення еталонів, знаменники, відтворюваність SHA та синтетичний контроль метрик до TEST.
- Марко реалізує порт і fallback, перевіряє M15-SEM після HTTP та mock. Давид перевіряє інтеграцію, гарантії незмінності, Skill та реалізує агент. Незалежні рецензенти за таблицею вище.

## INT-03 · повідомлення для паралельної перевірки

Виконані в сесії Давида реалізації — спільна AI-assisted чернетка. Наведені нижче повідомлення замінюють завдання INT-02 за актуальним станом. Усі особисті внески і незалежні рішення PENDING. Повідомлення не надсилалися.

### Публікація координатором

Після окремого дозволу повторити перевірку на момент публікації. Під час INT-03 git ls-remote не показав refs/heads/lab04/integration. Якщо гілка з’явилася, спершу отримати її та порівняти історію, зупинитися за розходження. Не застосовувати force. Перевірити SHA і склад комітів, врахувати локальні шляхи в логах pytest.

```powershell
git status -sb
git log --oneline lab03-verified..HEAD
git ls-remote origin refs/heads/lab04/integration
git push -u origin lab04/integration
git ls-remote origin refs/heads/lab04/integration
```

Команда push лише рекомендована. Команда починає роботу після підтвердження спільного SHA. Кожен робить git fetch origin та git switch -c <своя-гілка> origin/lab04/integration у чистому checkout, звіряє git rev-parse HEAD. Команди python нижче виконувати через .\.venv-lr3\Scripts\python.exe. У кожному повідомленні дозволені лише перелічені файли для змін. Перевіряти запропоновані зміни через git diff --check та Ruff. Особисто записати SHA, diff, команди, час, вихід і обмеження. Не створювати формальний коміт без змістовних змін.

**Микола · lab04/api.** Перевір API-27 за ролями, ownership, DTO і збереження API-26. Дозволені app/api/triage.py, app/services/triage.py, tests/api/test_triage.py, docs/api-contract.md. Виконай python -m pytest -q tests/api/test_triage.py tests/api/test_a01_review_regressions.py. Додай власний сценарій або виправ доведений дефект. Надай результати HTTP, зіставлення OpenAPI та SHA. Приймання потребує 401/403/404/422 без викликів, 200 для власника та незмінного старого контракту.

**Олександр · lab04/rules.** Перевір app/ai/rules.py, app/ai/cards.py, data/category_cards.json, tests/unit/test_triage_rules.py, змінюй лише їх. Виконай python -m pytest -q tests/unit/test_triage_rules.py. Додай синтетичний випадок заперечення або дубльованого ключа. Надай розбір одного конфлікту, докази детермінізму Top-2 і повтору DEV. Потрібна відповідність §2 без налаштування на TEST.

**Марко · lab04/provider.** Перевір app/ai/adapter.py, app/ai/base.py, app/ai/prompts.py, tests/unit/test_triage_provider.py. Змінюй лише ці файли. Виконай python -m pytest -q tests/unit/test_triage_provider.py tests/api/test_triage_semantics.py. Подай таблицю очікуваних та фактичних спроб, меж 4096/4097 і кодів fallback. Приймання потребує відсутності retry, передачі валідного account/high у M15-SEM і відхилення пошкодженого JSON.

**Гліб · lab04/evaluation.** Дозволені scripts/lr4_dev.py, scripts/evaluate_triage.py, tests/unit/test_triage_metrics.py, reports/lr4/dev-baseline.json. Виконай python -m scripts.lr4_dev і git diff -- reports/lr4/dev-baseline.json. Перерахуй бали вручну та підготуй оцінювач на синтетичних даних. Після створення тестів виконай python -m pytest -q tests/unit/test_triage_metrics.py. Доказ — збіг 4/4 за трьома DEV-метриками, перевірені знаменники і відсутність ID та еталонів у вході. До freeze не запускати TEST.

**Давид · lab04/agent-qa.** Дозволені tests/api/test_triage_semantics.py, tests/api/test_triage_safety.py, app/ai/agent.py, tests/unit/test_triage_agent.py. Виконай python -m pytest -q tests/api/test_triage.py tests/api/test_triage_semantics.py. Перевір M15-SEM і дев’ять таблиць, надай різницю знімків без приватних даних та рішення. У наступному етапі підготуй два шляхи агента і тести максимум одного читання й двох викликів. Позначай агентні перевірки PENDING до виконання.
