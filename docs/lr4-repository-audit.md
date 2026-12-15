# LR4-INT-01 · Аудит 15.12.2026

## G1 · походження PASS

Git origin — https://github.com/NureVarchenkoMykola/AI-in-software-engineering.git.
git rev-parse lab03-verified → 699f9956f225cd140c86db2b6a2ac88b30100712 (annotated tag, git cat-file -p).
git rev-parse "lab03-verified^{commit}" → 3381a23422445dc7bdc8b8daedb862295233c723.
Це початковий HEAD lab03/integration. git ls-remote origin підтвердив обидва SHA (tag і peeled), ту саму integration та HEAD origin 99b923126dee22e7f3d86cc503da8d196c60b059. Локально й на origin lab04/integration була відсутня. Створено локально від peeled SHA. До роботи лише ?? A01-human-review-evidence/ поза індексом.

За [звітом](lab-03.md), [журналом](ai-log.md) та [рев’ю](evidence/team/mykola-lr3-final-review.md) перевірено 9377a92, запис рев’ю 83d0a78 інтегровано 273fced (#13), закриття G10 оформлено 3381a23. Приймання ЛР3 з обмеженнями — 593/595 записів маніфестів підтверджено, спільний checkout Ruff обмежує простежуваність. Новий [T1](lr4-environment.md) не усуває цих обмежень.

Звірка дерев через git rev-parse підтвердила збіг HEAD:tests з cdc855d:tests (Frozen T1, 468be5ca1035c9b2e80e5bcedcf259b35ffc42fd) та HEAD:app з 9377a92:app (593c7eb31d8de32b0cc14677112a3d8814f166cb). git diff 9377a92 3381a23 -- app tests requirements-lr3-lock.txt порожній.

## Джерела і межі

Замість відсутнього Downloads/LR4 обидва файли знайдено в Downloads. LR4_Mini_Issue_Tracker_AI_Triage_Evaluation_main.docx §§1,10 посилаються на відсутній §12 (після §11 — джерела). Тому [адаптація](lr4-contract-proposal.md) потребує погодження. LR4_triage_data.zip містить лише два JSONL, каталог data був відсутній. Перевірено строгий UTF-8, непорожні рядкові id, title, description, expected_category, expected_priority, допустимі мітки, точну послідовність унікальних ID та SHA-256 байтів ZIP-entry і копії.

| Файл у data | ID | SHA-256 |
|---|---|---|
| triage-dev.jsonl | D01–D04 (4) | BF29384F1D195B60D1DE06A81F6AC868D65147D2C3F4299E8A7A6F5C29DCED3D |
| triage-test.jsonl | TRI-01–TRI-20 (20) | 1DD0AED607E6D6AFBD50307E4A41D9B72CD0E3D69FB69BD8239B7F954E1362B3 |

Зіставлення ID, описів і обох міток з таблицями §6 не показало розбіжностей у 24 рядках. У dev по одному прикладу на категорію, у test по п’ять. Це перевірка матеріалів без класифікації або налаштування.

## Від вимоги до коду

- lab-01.md — історична версія з непідтвердженим рев’ю. lab-02.md та README описують backend. За requirements.md FR-08 означає деталі практики. FR-24–26 / US-09 / BR-09 передбачають підбір практик студенту. У traceability.csv TR-0285 (AI-P01) вимагає маскування контактів та відсутності записів, NOT RUN. Не зараховувати тріаж як виконання US-09.
- architecture.md відводить AI окремий адаптер за сервісом. api-contract.md API-26 передбачає Student, текст запиту, профіль і каталог, fields/internships, disclaimer, порожній 200 або 503. Це несумісно з трьома полями поради й 200 при fallback. Зберігаємо API-26 без змін.
- app/main.py збирає FastAPI, config.py читає SIM_DB_PATH. api/dependencies.py розбирає Bearer, services/auth.py перевіряє сесію. services/internships.py зв’язує акаунт із company. data/uow.py має read_transaction з query_only. SQLite (data/db.py) містить user_account, session, student_profile, company, internship, application, обидві історії статусів і accepted_notification. Окремої таблиці коментарів немає.
- application має reference, FK, стан і часові поля, власного опису немає. Через JOIN отримали б однакову пораду для всіх кандидатів практики. Профіль створює ризик розкриття персональних даних. internship вже має title і description. Пропонуємо аналіз технічної проблеми, описаної компанією в завданні практики. Типові вакансії можуть не містити проблеми, точність на TRI не переноситься на вакансії. Окрема сутність звернення потребувала б нової схеми й життєвого циклу.
- tests/api (RBAC, internships, moderation, applications, HTTP), repository (UoW, history, rollback), concurrency та unit дають регресійний контур. Нові перевірки ізольовані за [планом](lr4-implementation-plan.md). У Git немає AGENTS.md. Є .agents/skills/internship-slice/SKILL.md v1 і references/slices.md. Поточна версія прямо виключає ЛР4.
