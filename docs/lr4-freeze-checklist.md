# INT-06 · умови контрольного запуску

- [x] Санація непублічних комітів і звірка попередніх тегів.
- [x] Датасети незмінні, TEST та фінальні сценарії не виконувалися.
- [x] Перевірено негативні сценарії test_gate, test_manifest, test_artifact та реальну відсутність тегу. Синтетична зміна кожного з п’яти файлів окремо відхиляється. [Git probe](../reports/lr4/int06-guard.txt) підставив лише HEAD замість пошуку тегу в пам’яті.
- [x] Командний тег і віддалену гілку звірено на 4d2c56dab1fd1a265dbc96892223ddf14d7dc4d0.
- [x] Перевірено походження та файли інтегрованого діапазону. Перед push повторюється скан фінального коміту.
- [x] Чотири внески, п’ять злитих PR, [рішення рецензентів і підтвердження координатора](lr4-integration-audit.md).
- [x] Блокувальні зауваження усунені. Академічні обмеження F05–F06 залишаються у [реєстрі](lr4-findings-registry.md).
- [x] Після інтеграції 615 passed. DEV відтворено двічі. Версії правил, карток та prompts визначає тег.
- [x] Координатор дозволив публікацію після перевірок. Доказ завершення — збіг HEAD, локального та віддаленого peeled SHA тегу й verify(TAG).

Нижче одноразова процедура створення для координатора. За наявності тегу пропустити створення. За наявності маніфесту виконувати лише перевірку. Зупинитися при будь-якій помилці. Не переміщувати наявний тег.

```powershell
$python = '.\.venv-lr3\Scripts\python.exe'
$sha = git rev-parse HEAD
if ($sha -ne (Read-Host 'Погоджений SHA') -or (git status --porcelain)) { throw 'Check checkout' }
git tag -a lab04-pre-evaluation $sha -m 'Reviewed LR4 pre-evaluation version'
if ($LASTEXITCODE) { throw 'Tag failed' }
if ((git rev-parse 'lab04-pre-evaluation^{commit}') -ne $sha) { throw 'Tag mismatch' }
& $python -m scripts.lr4_freeze
if ($LASTEXITCODE) { throw 'Manifest failed' }
& $python -c "from scripts.lr4_freeze import verify,TAG; print(verify(TAG))"
if ($LASTEXITCODE) { throw 'Verification failed' }
```

Архівувати reports/lr4/pre-evaluation.json окремо з SHA, залишити HEAD на зафіксованій версії. Лише за підтвердженням координатора виконати `git push origin refs/tags/lab04-pre-evaluation`. Контрольні команди з manifest належать INT-07.
