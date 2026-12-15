# INT-06 · умови контрольного запуску

- [x] Санація непублічних комітів і звірка попередніх тегів.
- [x] Датасети незмінні, TEST та фінальні сценарії не виконувалися.
- [x] Перевірено негативні сценарії test_gate, test_manifest, test_artifact та реальну відсутність тегу. Синтетична зміна кожного з п’яти файлів окремо відхиляється. [Git probe](../reports/lr4/int06-guard.txt) підставив лише HEAD замість пошуку тегу в пам’яті.
- [x] Командний тег і віддалену гілку звірено на 4d2c56dab1fd1a265dbc96892223ddf14d7dc4d0.
- [ ] Повторити аудит на інтегрованому SHA.
- [ ] Чотири PR з незалежними review, огляд агента Марком і приймання Давидом.
- [ ] Інтегрувати прийняте зі збереженням авторства, звірити [findings](lr4-findings-registry.md) та рішення щодо адаптації.
- [ ] Повторити тести після інтеграції, перевірити статус, хеші й завершення налаштування правил, карток, prompts.
- [ ] Після рішення координатора зафіксувати погоджений SHA і перевірити manifest.

Команди лише після всіх передумов у чистому checkout з кореня. Зупинитися при будь-якій помилці. Не переміщувати наявний тег.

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
