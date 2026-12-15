# ЛР4 · план команди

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
