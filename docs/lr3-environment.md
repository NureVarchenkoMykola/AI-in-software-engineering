# LR3-INT-04 · Baseline і середовище ЛР3

`.venv-lr3` ізолює інструменти вимірювання ЛР3 від попередньої `.venv`. Студент створив окреме чисте середовище, встановив залежності ЛР2 та додав інструменти з constraints оригінального lock. Перевірка LR3-INT-04 використала явний інтерпретатор `.\.venv-lr3\Scripts\python.exe`.

## Ідентифікатори бази

| Артефакт | Значення |
|---|---|
| Гілка | `lab03/integration` |
| HEAD до документаційних змін | `db86a95fa2403e34db98feb239116a9b865fe788` |
| R0, кандидат до початкових вимірювань | `26bb87039ccc0529627d6f0fb502fd52b35c148c` (`lab02-implemented`) |
| Дерево app/ | `593c7eb31d8de32b0cc14677112a3d8814f166cb` |
| Дерево T0 | `c7d728937eb8cb06abe3ffb03a7c692b6775c654` |
| Skill internship-slice v1 | `4fd42d5054321bf78ad4a139c9b3d6457a3c3706` |

Дерева app/ і tests/ на інтеграційній гілці збігаються з R0. Історичний незалежний прогін ЛР2 виконано на Python 3.14.10. Для ЛР3 зафіксовано Python 3.14.5. Початкові вимірювання ще не виконано.

## Фактичні версії та lock

Перевірено на Windows 11, build 26300, AMD64, 64-bit.

| Компонент | Версія |
|---|---|
| Python | 3.14.5 |
| SQLite через sqlite3 | 3.50.4 |
| pip | 26.1.1 |
| pytest | 9.2.0 |
| pytest-cov | 7.1.0 |
| coverage | 7.18.0 |
| Bandit | 1.9.4 |
| Ruff | 0.17.6 |

У локальному середовищі `pip check` повернув `No broken requirements found.`, exit 0. Нормалізоване зіставлення імен пакетів підтвердило точну відповідність `pip freeze` і `requirements-lr3-lock.txt`. Усі 31 версія з `requirements-lock.txt` збережені. Разом 39 пакетів у `pip freeze`; pip зафіксований окремо.

Додаткові пакети: `pytest-cov==7.1.0`, `coverage==7.18.0`, `bandit==1.9.4`, `PyYAML==6.0.4`, `stevedore==5.10.0`, `rich==15.0.0`, `markdown-it-py==4.3.0`, `mdurl==0.1.2`.

SHA-256 `requirements-lr3-lock.txt` — `c5b31b1f597d3e294294a8c659fcffd523e06709b81a2ee8217b4e199ec0064d`. У LR3-INT-04-R2 студент нормалізував 39 закінчень рядків із CRLF до LF. Назви й версії всіх 39 пакетів та відповідність pip freeze збережено. Попередній SHA-256 зафіксовано в AI-журналі. `.venv-lr3/`, `.coverage` і `.coverage.*` ігноруються через локальний `.git/info/exclude`. В інших клонах ці правила слід перевірити окремо.

## Відтворення учасником команди

Після отримання погодженого lock використайте точний Python 3.14.5, 64-bit, у чистому checkout. У прикладі `py -3.14` має вказувати на потрібний patch release. Якщо лаунчер вибирає інший, викличте потрібний інтерпретатор за повним шляхом. Команди нижче призначені для майбутнього відтворення.

```powershell
py -3.14 --version
if (Test-Path .venv-lr3) { throw 'Потрібен новий каталог середовища' }
py -3.14 -m venv .venv-lr3
$python = (Resolve-Path .\.venv-lr3\Scripts\python.exe).Path
& $python -B -c "import sys, sqlite3, platform; print(sys.executable, sys.version.split()[0], sqlite3.sqlite_version, platform.platform(), platform.machine()); assert sys.version_info[:3] == (3, 14, 5) and sqlite3.sqlite_version == '3.50.4'"
if ($LASTEXITCODE -ne 0) { throw 'Python або SQLite відрізняються від baseline' }
if ((Get-FileHash requirements-lr3-lock.txt -Algorithm SHA256).Hash -ne
    'C5B31B1F597D3E294294A8C659FCFFD523E06709B81A2EE8217B4E199EC0064D') { throw 'Lock SHA-256 відрізняється' }
& $python -m pip install pip==26.1.1
if ($LASTEXITCODE -ne 0) { throw 'Встановлення pip завершилося помилкою' }
& $python -m pip install -r requirements-lr3-lock.txt
if ($LASTEXITCODE -ne 0) { throw 'Встановлення lock завершилося помилкою' }
& $python -m pip --version
& $python -m pip check
if ($LASTEXITCODE -ne 0) { throw 'pip check завершився помилкою' }
$expected = @(Get-Content requirements-lr3-lock.txt | Where-Object { $_ -match '^[^#\s]+==' } | Sort-Object)
$actual = @(& $python -m pip freeze | Sort-Object)
if ($LASTEXITCODE -ne 0 -or $expected.Count -ne 39 -or $actual.Count -ne 39 -or
    (Compare-Object $expected $actual)) { throw 'Пакети відрізняються від lock' }
& $python -m pip show pytest pytest-cov coverage bandit ruff | Select-String '^(Name|Version):'
git check-ignore -v -- .venv-lr3/Scripts/python.exe .coverage .coverage.sample
```

Для T0/T1 і M1–M3 зафіксувати однакові Python, SQLite, інструменти й lock, конфігурацію pytest та сканерів, області аналізу, свіжі синтетичні fixtures та режими запуску. У кожній парі T0/T1 для однієї мутації звіряти дерево app/. Час порівнювати на одному хості за однакових умов запуску. Lock фіксує версії пакетів, а сумісність wheels і фактичні версії системних компонентів залежать від платформи та доступності пакетів. Середовища інших учасників ще не перевірено. [План експерименту](lr3-experiment-plan.md)
