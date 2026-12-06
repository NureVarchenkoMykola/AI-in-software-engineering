# Ручна демонстрація LR2 · 06.12.2026

Джерело — результати, повідомлені Тавдгірідзе Давидом у LR2-INT-43, та діагностичні прогони LR2-INT-39–42. HEAD демонстрації — `a2083c7ad5644426391f42a4ad4fd5d4f1a7f427`. Загальний статус — **PARTIAL**. Незалежне приймання G10 очікується.

| Перевірка | Результат |
|---|---|
| Uvicorn, Swagger UI, OpenAPI, Health | PASS |
| Реєстрація Student і Company Representative | PASS |
| Bootstrap адміністратора і створення Moderator | PASS |
| Student Profile GET/PATCH | PASS |
| Українське ім’я й академічна група | PASS після коректного UTF-8 декодування |
| RBAC | PASS для перевірених вручну сценаріїв |
| Створення Internship і Draft → Pending Review → Published | PASS |
| Catalogue та Internship Details | PASS |
| Комбіновані фільтри каталогу | NOT RUN |
| Application Draft, Resume, Save | PASS |
| Приховування Draft від компанії | PASS |
| Draft → Submitted → Under Review → Interview → Accepted | PASS |
| Reference, history, Candidate Projection | `APP-000001`, п’ять подій, рівно сім дозволених полів |
| Accepted Notification, Mark Read і повторний Mark Read | PASS, unread count після прочитання — 0 |
| Персистентність після перезапуску | PASS. PID 31936 → 28888, усі порівняння даних True. Повний журнал зупинки й запуску не надано. |
| Backup | Exit 0, 118784 байти |
| Перевірка backup | Integrity, foreign keys і required tables — PASS |
| Ручний Restore | FAIL на maintenance-автентифікації, до копіювання SQLite |
| Зіставлення відновлених даних і відкликання старих сесій вручну | NOT RUN |

## Завершення діагностичного циклу

- **LR2-INT-39.** Цільові CLI-тести — 3 passed. Ручні bootstrap і provisioning згодом пройшли.
- **LR2-INT-40.** Read-only проба підтвердила шляхи, цілісність backup, роль і пароль у тому запуску.
- **LR2-INT-41.** Синтетичний CLI Restore успішний. Repository-прогін — 2 passed, 1 warning. Локальний trace ручного збою завершився InvalidCredentials до копіювання SQLite.
- **LR2-INT-42.** Обидва механізми отримали той самий запис, хеш і пароль та відхилили введення. Повторна проба через getpass також дала exit 4. Причина розбіжності між окремими введеннями пароля — UNKNOWN. Дефект реалізації Restore не підтверджено.
- **LR2-INT-43.** Повторні спроби на хості Давида припинено. Незалежний Restore передано Максименку Марку.
