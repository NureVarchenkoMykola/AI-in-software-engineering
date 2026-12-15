# INT-06 · очищення неопублікованої історії

Давид явно дозволив реконструкцію лише lab03-verified..lab04/integration і публікацію після аудиту. Fetch без тегів, ls-remote, перевірки ancestry, refs, двох worktree та stash не виявили іншої залежної гілки. Перед записом було понад 120 GiB вільного місця. У локальному несинхронізованому каталозі профілю поза checkout створено приватний bundle повної історії лише refs/heads/lab04/integration з ACL користувача. Повторна перевірка git bundle verify дала exit 0 після того, як PowerShell сприйняв повідомлення Git зі stderr як помилку. Не завантажувати bundle, не видаляти без дозволу.

| Етап | Старий SHA | Очищений SHA | Незмінне повідомлення | Файлів у знімку з редагуванням |
|---|---|---|---|---:|
| INT-01 | 5844b0a73b9edc4415f117c74d65b1c08c2e2386 | da96d368530eab30a9550d86f0342123b6a4d811 | docs(lr4): verify lab03 baseline, import triage datasets and propose integration plan | 2 |
| INT-02 | 06988a51973e7ac1f1ec86b124d78fde5f8b4e53 | 40a37fa7d6383bb70f41ebf8c887182222457b62 | feat(lr4): formalize triage contract and implement deterministic classification and retrieval | 3 |
| INT-03 | 2bacf4d77c9733f36fe501751043e82615220ba4 | 85c90058c92f14942a9a8dbbe921be79ea2c686e | feat(lr4): integrate triage API, mock provider, strict validation and fallback | 5 |
| INT-04 | 68214101dbeeeef839d0abc7cfc5338af6c0d798 | 85d26aa9028bb766aa40a8b372edaed246412fb5 | feat(lr4): implement bounded agentic triage and execution tracing | 6 |
| INT-05 | f1698bd02fae065e6a1f579e92f4daa92e9cfca1 | 956b1b8dadf54629300d850a7ae09e1324067c3b | feat(lr4): add evaluation harness, reproducible metrics and security verification | 6 |

Для кожного знімка в окремому індексі read-tree завантажив старе дерево. Змінені blobs внесено через hash-object та update-index. Після write-tree замінено лише tree і parent у заголовку коміту. Для всіх п’яти автор, committer, дати й повідомлення побайтово збігаються, авторство перевіряється через git log --format=fuller. Підписів не було. Кандидат lab04/int06-sanitized перевірено перед перемиканням через detached HEAD і update-ref з перевіркою старого SHA.

## Redacted evidence

У reports/lr4 перелік накопичувальний. INT-01 t1.txt і t1-lr3.txt, INT-02 додано int02-checks.md, INT-03 int03-focused.txt та int03-full.txt, INT-04 int04-full-initial.txt. INT-05 містить ті самі шість очищених файлів. Локальні префікси замінено маркерами, у двох версіях traceback використано Bearer [REDACTED_TEST_TOKEN]. Це відредаговані докази. Статистика, причини, стек, перший збій, дослід CLOCK_UNSAFE і повторний успіх збережені.

Контекст помилки в test_agent_api, tmp_path і створений fixture обліковий запис вказують на локальну тимчасову сесію. Ознак робочого токена немає. Якщо копію тестової БД зберегли й використовують, завершити відповідну сесію перед використанням. Реальні облікові записи не змінювалися.

[Протокол і хеші](../reports/lr4/int06-history-audit.txt). ЛР1–ЛР3 збережено через незмінний корінь діапазону і попередні теги. Під час реконструкції не змінено app включно зі SQLite, tests, scripts, data, lock, вимоги, API та CSV. Окремий наступний a47102f додає дерево data і межі до опису freeze. Згадки старих SHA й локальних шляхів у попередніх висновках описують стан до очищення.

Аудит перевіряє точне значення старого токена в пам’яті, типові ключі, приватні шляхи, рядки підключення, паролі, непрозорі токени, заборонені імена й розширення та ancestry. Збіги в API/CSV порівняно з повними рядками ЛР3. Шаблони не доводять абсолютної відсутності секретів. Старі об’єкти можуть залишатися у приватному bundle та reflog. Примусового GC, очищення reflog чи force push немає.
