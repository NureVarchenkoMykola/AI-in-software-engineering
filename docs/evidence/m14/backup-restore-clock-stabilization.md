# LR2-INT-46/47 · Детермінований годинник Backup/Restore

Baseline — `8f671ab6ba4d2f9bc63572cbdf3263670db1d2e5`. Інтегрований HEAD — `7e692e4923088ebb07aa3405e11f6ed888441f10`. Він містить внески Миколи та Марка. Код застосунку й тести Backup/Restore збігалися з baseline до цього патча.

## LR2-INT-46 · відтворення

Первинний інтегрований pytest завершився з 1 failed, 309 passed, 1 warning in 192.37s. Останній GET до вихідного застосунку повернув 500. Тіло відповіді та внутрішній виняток не збережено. Звичайний повторний прогін дав 310 passed, 1 warning in 203.73s.

Fixture фіксувала календарний час у `NOW`, а перевірка безпеки використовувала також реальний `monotonic()`. Зсув монотонного часу на +2 с після Restore відтворив HTTP 500 `CLOCK_UNSAFE` з винятком `ClockUnsafe` на обох SHA. Це підтверджений механізм нестабільності та ймовірне пояснення первинного 500. Причину саме первинного 500 остаточно не підтверджено.

## LR2-INT-47 · зміна

Fixture `source` отримує `monkeypatch` і фіксує `app.services.auth.monotonic` на `10.0`, як у тестах maintenance CLI. Обидва джерела тестового часу мають нульовий приріст. Підміна діє до завершення fixture та його TestClient. Всі наявні assertions залишено, зокрема 401 на копії, 200 на джерелі та порівняння станів.

## Safety review

Тести використовують `tmp_path`, локальний TestClient і синтетичні fixtures. Патч не змінює production-годинник, допустиме відставання, параметри SQLite, нормативні файли чи трасування. Retry та sleep у патчі відсутні. G10 залишається відкритим.

## Перевірки LR2-INT-47

Windows, Python 3.14.5, SQLite 3.50.4. Для контрольної проби встановлено зовнішнє джерело монотонного часу до запуску pytest. Після Restore його зміщено на +2 с. Fixture продовжувала отримувати 10.0, і проба підтвердила відновлення зовнішнього джерела після teardown.

| Перевірка | Результат | Exit |
|---|---|---:|
| Контрольна проба після Restore | 1 passed, 1 warning in 1.69s | 0 |
| `tests/repository/test_backup_restore.py` | 2 passed, 1 warning in 2.71s | 0 |
| `tests/api/test_moderation.py` та Backup/Restore | 14 passed, 1 warning in 20.26s | 0 |
| Auth rollback і clock regression у final guards | 2 passed, 1 warning in 1.55s | 0 |
| Ruff E4,E7,E9,F,I | All checks passed | 0 |
| Повний `pytest -q -p no:cacheprovider` | 310 passed, 1 warning in 189.30s | 0 |
| `git diff --check` | PASS | 0 |

Clock safety перевірено через `tests/api/test_auth.py::test_signup_clock_failure_rolls_back` і `tests/api/test_final_guards.py::test_clock_regression_fails_closed_for_real_core_read_and_write`. Попередження — наявна депрекація httpx у Starlette TestClient. Автоматичних ітерацій виправлення після первинного патча — 0.
