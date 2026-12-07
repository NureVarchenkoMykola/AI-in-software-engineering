# Ручна демонстрація LR2

Статус — **NOT RUN**. Тривалість — 10–15 хвилин. Учасники заздалегідь встановлюють залежності за [README](../../../README.md). Під час показу використовуйте тимчасову БД і синтетичні облікові дані. Наведені результати є очікуваннями.

## 0–3 хв · Moderator і запуск

У першому PowerShell із кореня репозиторію виконайте команди. Для інтерактивних запитів використайте `demo-admin@example.org` і `demo-reviewer@example.org` та окремі демонстраційні паролі довжиною щонайменше 15 символів.

```powershell
$python = (Resolve-Path .\.venv\Scripts\python.exe).Path
$demo = Join-Path ([IO.Path]::GetTempPath()) ('sim-demo-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $demo | Out-Null
$env:SIM_DB_PATH = Join-Path $demo 'demo.sqlite'
& $python -m app.cli bootstrap-admin --maintenance
& $python -m app.cli create-staff --role Moderator
& $python -m uvicorn app.main:create_app --factory --host 127.0.0.1 --port 8000
```

У другому терміналі PowerShell 7 перевірте health і Swagger. Функція перетворює наведені об’єкти на JSON.

```powershell
$base = 'http://127.0.0.1:8000'
Invoke-RestMethod "$base/health"
Start-Process "$base/docs"
function Send-DemoJson($path, $payload, $headers = @{}) {
    $json = $payload | ConvertTo-Json -Depth 8 -Compress
    Invoke-RestMethod -Method Post -Uri "$base$path" -Headers $headers -ContentType 'application/json' -Body $json
}
$student = Send-DemoJson '/api/v1/auth/signup' @{
    email = 'demo-student@example.org'; password = 'Synthetic Demo Student Password'; role = 'Student'
}
$company = Send-DemoJson '/api/v1/auth/signup' @{
    email = 'demo-company@example.org'; password = 'Synthetic Demo Company Password'
    role = 'Company Representative'; company_name = 'Demo Workshop'
}
$reviewerPassword = Read-Host 'Синтетичний пароль Moderator' -MaskInput
$moderator = Send-DemoJson '/api/v1/auth/login' @{
    email = 'demo-reviewer@example.org'; password = $reviewerPassword
}
$s = @{ Authorization = "Bearer $($student.token)" }
$c = @{ Authorization = "Bearer $($company.token)" }
$m = @{ Authorization = "Bearer $($moderator.token)" }
```

## 3–7 хв · Практика, модерація та пошук

```powershell
$management = '/api/v1/companies/me/internships'
$created = Send-DemoJson $management @{
    title = 'Demo Backend'; direction = 'Software'; technology_stack = @('Python','SQLite')
    description = 'Synthetic backend internship'; responsibilities = 'Build a demo API'
    requirements = 'Python'; places = 1; location = 'Kyiv'; work_format = 'Remote'
    duration = '4 weeks'; mentor_contact = 'Synthetic demo mentor'
    deadline = (Get-Date).AddDays(30).ToString('yyyy-MM-dd')
} $c
$id = $created.internship_id
$sent = Send-DemoJson "$management/$id/commands" @{ action = 'send_for_review'; expected_status = 'Draft' } $c
$review = Invoke-RestMethod "$base/api/v1/moderation/internships/$id" -Headers $m
$approved = Send-DemoJson "/api/v1/moderation/internships/$id/commands" @{
    action = 'approve'; review_revision = $review.review_revision
} $m
Invoke-RestMethod "$base/api/v1/internships?q=Demo&work_format=Remote" -Headers $s
```

Покажіть Published у результаті пошуку та актуальний `review_revision` у запиті модерації.

## 7–11 хв · Draft, Submit, Accept і Mark Read

```powershell
$draft = Send-DemoJson "/api/v1/internships/$id/applications" @{ initial_status = 'Draft' } $s
$reference = $draft.application_reference
$owner = "/api/v1/students/me/applications/$reference"
$candidates = "$management/$id/candidates"
Invoke-RestMethod "$base$candidates" -Headers $c
$submitted = Send-DemoJson "$owner/status-commands" @{ expected_status = 'Draft'; target_status = 'Submitted' } $s
Invoke-RestMethod "$base$candidates" -Headers $c
$companyCommand = "$candidates/$reference/status-commands"
$reviewed = Send-DemoJson $companyCommand @{ expected_status = 'Submitted'; target_status = 'Under Review' } $c
$interview = Send-DemoJson $companyCommand @{ expected_status = 'Under Review'; target_status = 'Interview' } $c
$accepted = Send-DemoJson $companyCommand @{ expected_status = 'Interview'; target_status = 'Accepted' } $c
$dashboard = '/api/v1/students/me/dashboard'
$notice = Invoke-RestMethod "$base$dashboard" -Headers $s
$notice | Select-Object unread_count,latest_unread
$notificationId = $notice.latest_unread.notification_id
$mark = "/api/v1/students/me/notifications/$notificationId/mark-read"
$first = Invoke-RestMethod -Method Post -Uri "$base$mark" -Headers $s
$repeat = Invoke-RestMethod -Method Post -Uri "$base$mark" -Headers $s
$first.read_at -eq $repeat.read_at
Invoke-RestMethod "$base$dashboard" -Headers $s | Select-Object unread_count,latest_unread
Invoke-RestMethod "$base$owner" -Headers $s | Select-Object application_reference,application_status,history
```

Очікується прихована Draft до Submit, той самий reference у переходах, один unread після Accept і нуль після Mark Read.

## 11–15 хв · Restart, backup та ізольований restore

Зупиніть API в першому терміналі та запустіть тією самою командою з тим самим `SIM_DB_PATH`. У другому терміналі повторіть авторизований GET Dashboard і деталей. Очікується Accepted і `unread_count=0`.

Ще раз зупиніть API в першому терміналі. Створіть перевірену копію та окремий restore-файл.

```powershell
$copies = Join-Path $demo 'copies'
New-Item -ItemType Directory -Path $copies | Out-Null
& $python -m app.cli backup --directory $copies
$backup = Get-ChildItem -LiteralPath $copies -Filter 'sim-backup-*.sqlite' |
    Sort-Object Name -Descending | Select-Object -First 1
$restored = Join-Path $demo 'restored.sqlite'
& $python -m app.cli restore-test --backup $backup.FullName --destination $restored --maintenance
$env:SIM_DB_PATH = $restored
& $python -m uvicorn app.main:create_app --factory --host 127.0.0.1 --port 8000
```

У другому терміналі повторіть GET Dashboard зі старим Bearer. Очікується `401`. Отримайте нову сесію через Login з тими самими синтетичними credentials та перевірте стан на відновленій копії.

```powershell
$restoredLogin = Send-DemoJson '/api/v1/auth/login' @{
    email = 'demo-student@example.org'; password = 'Synthetic Demo Student Password'
}
$restoredStudent = @{ Authorization = "Bearer $($restoredLogin.token)" }
Invoke-RestMethod "$base$dashboard" -Headers $restoredStudent
```

Запишіть дату, виконавців, SHA, фактичні статуси та відхилення. У збережених матеріалах вилучіть токени й паролі.


## Звірка виконання · LR2-INT-53

Первинний [прогін 06.12.2026](manual-demo-results.md) лишається історичним доказом. Restore Давида зупинився на автентифікації. Згодом [Марко](../team/marko-restore-verification.md) виконав окремий незалежний Restore із перевіркою старої сесії у другому циклі.

Ручний каталог 07.12.2026 — **8/8 PASS** на програмному SHA `4920fa5`. Попередня спроба на копії БД дала INVALID_CREDENTIALS з невстановленою причиною. Для успішного прогону використано нову синтетичну SQLite-БД, штатні CLI й API та чотири Published-практики. MF-05 повернув перетин [1], MF-06 — HTTP 200 з порожнім масивом, MF-07 відновив початковий нефільтрований результат, MF-08 підтвердив незмінність байтів БД. [Оригінальний JSON](catalogue-filter-evidence.json) · [Хеш і межі](final-verification.md)

Для повтору в ізольованому середовищі створіть по одній практиці з комбінаціями A/Remote/q, A/Office/q, B/Remote/q і A/Remote/без q. Перевірте окремі фільтри, їх перетин, несумісну комбінацію й GET без query. Порівняйте хеші SQLite до і після лише GET, а в доказ внесіть статуси, ID та булеву рівність. Перевірки віджета Reset і графічного Empty State залишаються окремими.
