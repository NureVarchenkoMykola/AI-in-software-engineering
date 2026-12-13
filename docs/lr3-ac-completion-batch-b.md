# LR3-INT-10-R3 — Acceptance Coverage Completion Batch B

Гілка `lab03/g6-coverage` почалася від `09cf86280f13314bfb979a2b6f8b3071cca3799c`. R0 — `26bb87039ccc0529627d6f0fb502fd52b35c148c`. Дерево застосунку — `593c7eb31d8de32b0cc14677112a3d8814f166cb`. Starting tests tree — `56f718cea4bfa25c12eaef33d22c4629e2145077`. Віддалені SHA G6 і G5 звірено через `git ls-remote`. G5 перебуває на `2e8d38c69455145dbaf601292fbe316cc3e880f1`.

## Нормативні оракули

| ID | Джерело | Доказ Batch B |
| --- | --- | --- |
| P03 | FR-14, AC-06.4, TR-0038, API-11/13, §5 | Власну заявку штатно доведено до Withdrawn. OpenAPI не має DELETE на маршруті деталей. Спроба DELETE повертає нормативні 405, METHOD_NOT_ALLOWED і Allow із GET. Знімок заявки та історії і наступний GET збігаються з початковими. |
| P05 | FR-16/17, AC-07.7, LR1-AC-09, TR-0050/0148, API-15/17/18 | POST і PATCH відхиляють від'ємне та рядкове places з 422 і без мутацій. Два окремі успішні PATCH очищують places або technology_stack. Send повертає 409 INCOMPLETE_DRAFT та помилку відповідного поля. Рядок, revision та історія збережені. Сценарії HUM-05 щодо календаря, високосної дати й спливу дедлайну не дублюються. |
| P06 | FR-21, AC-08.6, TR-0063, API-22 | SQLite підтверджує одну заявку Draft. GET власника повертає рівно дві порожні групи та залишає знімок незмінним. Графічний Empty State потребує окремого доказу. |
| P07 | FR-05, LR1-AC-05, DT-07 / TR-0245, API-06 | PATCH та наступний GET повертають явно задані списки зі збереженням першої появи, написання та порядку, з обрізаними пробілами й Unicode-дедуплікацією. |
| P08 | FR-21/22, LR1-AC-10, TR-0149, API-06/22/23 | Обидва кандидати переходять до Accepted за places=1. SQLite зберігає Published та places=1. Після редагування профілю другого студента API-22 повертає актуальні дані й точні сім дозволених полів. |

## Виконання

Перевірено Python 3.14.5, SQLite 3.50.4 і точний збіг усіх 39 залежностей із lock-файлом. У змінених модулях текст є префіксом від starting HEAD до першого нового тесту, а AST успадкованих декларацій збігається. Додано шість функцій і вісім випадків. Усі 341 успадкований node ID збережено в початковому відносному порядку. Повний збір має 349 унікальних ID.

| Перевірка | Підсумок | pytest, с | Зовнішній час, с | Exit |
| --- | --- | ---: | ---: | ---: |
| Цільовий збір | 8 collected | 1.00 | 1.89 | 0 |
| Цільовий прогін | 8 passed, 1 warning, 0 failed/skipped/errors | 5.83 | 7.02 | 0 |
| Повний збір | 349 collected, 0 collection errors | 1.32 | 2.41 | 0 |

Повні node IDs, команди, SHA-256 тестових модулів і тривалість записано в [run-metadata.json](../reports/lr3/ac-completion/batch-b/run-metadata.json). Сирі логи й [маніфест](../reports/lr3/ac-completion/batch-b/SHA256SUMS) збережено поруч. Warning стосується застарілого способу використання httpx у Starlette TestClient.

Повна регресія залишається NOT RUN для Batch B. Прогноз після майбутнього об'єднання — 338 + 6 + 8 = 352. Поточний збір G6 не включає HUM-05. G5 і G6 OPEN. T1 NOT FROZEN. Остаточне рішення щодо AC залишається за оглядом сукупних доказів.

## Повний код нових функцій


### tests/api/test_application_withdraw.py

```python
def test_terminal_application_has_no_delete_operation(draft):
    client, path, _, student, _, _, command_url = draft
    _submit(draft)
    withdrawn = client.post(command_url, headers=student, json={
        "expected_status": "Submitted", "target_status": "Withdrawn",
    })
    assert withdrawn.status_code == 200
    detail_url = command_url.removesuffix("/status-commands")
    before = client.get(detail_url, headers=student)
    assert before.status_code == 200
    assert before.json()["application_status"] == "Withdrawn"
    snapshot = stored(path)

    schema = client.get("/openapi.json")
    assert schema.status_code == 200
    methods = schema.json()["paths"]["/api/v1/students/me/applications/{reference}"]
    assert "get" in methods and "delete" not in methods

    rejected = client.delete(detail_url, headers=student)
    assert rejected.status_code == 405
    assert rejected.json() == {"code": "METHOD_NOT_ALLOWED", "message": "Метод недоступний"}
    assert "GET" in {method.strip() for method in rejected.headers["allow"].split(",")}
    after = client.get(detail_url, headers=student)
    assert after.status_code == 200 and after.json() == before.json()
    assert stored(path) == snapshot
```

### tests/api/test_candidate_status.py

```python
def test_second_accept_preserves_places_and_live_candidate_projection(application_app):
    client, path, company, first, _ = application_app
    second = register(client, "second-candidate@example.org", "Student")
    identifier = internship(client, path, company, places=1)
    references = []
    for student in (first, second):
        created = apply(client, student, identifier, "Submitted")
        assert created.status_code == 201
        reference = created.json()["application_reference"]
        references.append(reference)
        url = PATH.format(internship_id=identifier, reference=reference)
        for previous, target in (
            ("Submitted", "Under Review"),
            ("Under Review", "Interview"),
            ("Interview", "Accepted"),
        ):
            result = _command(client, company, url, previous, target)
            assert result.status_code == 200
            assert result.json()["application_status"] == target

    with read_transaction(path) as connection:
        practice = connection.execute(
            "SELECT status, places FROM internship WHERE id = ?", (identifier,),
        ).fetchone()
        assert tuple(practice) == ("Published", 1)
        applications = connection.execute(
            "SELECT reference, status FROM application WHERE internship_id = ? ORDER BY id",
            (identifier,),
        )
        assert [tuple(row) for row in applications] == [(ref, "Accepted") for ref in references]

    profile = {
        "full_name": "Updated Candidate", "academic_group": "Private Group",
        "contact_email": "updated-contact@example.org", "phone_number": "+380501234567",
        "skills": ["SQLite"], "interests": ["Testing"],
    }
    updated = client.patch("/api/v1/students/me/profile", headers=second, json=profile)
    assert updated.status_code == 200
    response = client.get(f"/api/v1/companies/me/internships/{identifier}/candidates", headers=company)
    assert response.status_code == 200
    body = response.json()
    assert body["withdrawn_history"] == []
    assert [row["application_reference"] for row in body["candidates"]] == references
    assert all(set(row) == FIELDS for row in body["candidates"])
    assert body["candidates"][1] == {
        "application_reference": references[1], "application_status": "Accepted",
        "full_name": "Updated Candidate", "contact_email": "updated-contact@example.org",
        "phone_number": "+380501234567", "skills": ["SQLite"], "interests": ["Testing"],
    }
```

### tests/api/test_candidates.py

```python
def test_candidate_list_is_empty_when_only_drafts_exist(application_app):
    client, path, company, student, _ = application_app
    identifier = internship(client, path, company)
    reference = _submit(client, student, identifier, initial="Draft")
    before = _snapshot(path)
    assert [
        (row["reference"], row["internship_id"], row["status"]) for row in before[0]
    ] == [(reference, identifier, "Draft")]

    response = client.get(PATH.format(internship_id=identifier), headers=company)
    assert response.status_code == 200
    assert response.json() == {"candidates": [], "withdrawn_history": []}
    assert _snapshot(path) == before
```

### tests/api/test_internships.py

```python
@pytest.mark.parametrize("places", [-1, "2"], ids=["negative", "numeric-string"])
def test_places_rejects_remaining_strict_invalid_values(management, places):
    client, path, _ = management
    headers = register(client)
    draft = create(client, headers, FULL)
    detail = f"{URL}/{draft['internship_id']}"
    before = stored(path)
    for method, url in (("POST", URL), ("PATCH", detail)):
        response = client.request(method, url, headers=headers, json={"places": places})
        assert response.status_code == 422
        assert response.json()["code"] == "VALIDATION_ERROR"
        assert stored(path) == before


@pytest.mark.parametrize(("field", "value"), [("places", None), ("technology_stack", [])],
                         ids=["missing-places", "empty-stack"])
def test_incomplete_draft_send_rejects_missing_places_or_stack(management, field, value):
    client, path, wall = management
    headers = register(client)
    draft = create(client, headers, FULL)
    detail = f"{URL}/{draft['internship_id']}"
    _, initial_history = stored(path)

    cleared = client.patch(detail, headers=headers, json={field: value})
    assert cleared.status_code == 200
    assert cleared.json()["status"] == "Draft"
    assert {key: cleared.json()[key] for key in FULL} == FULL | {field: value}
    before = stored(path)
    assert before[1] == initial_history
    with read_transaction(path) as connection:
        assert connection.execute("SELECT review_revision FROM internship").fetchone()[0] == 0

    wall[0] += timedelta(seconds=1)
    rejected = client.post(
        f"{detail}/commands", headers=headers,
        json={"action": "send_for_review", "expected_status": "Draft"},
    )
    assert rejected.status_code == 409
    assert rejected.json()["code"] == "INCOMPLETE_DRAFT"
    assert [issue["field"] for issue in rejected.json()["field_errors"]] == [field]
    after = client.get(detail, headers=headers)
    assert after.status_code == 200 and after.json() == cleared.json()
    assert stored(path) == before
```

### tests/api/test_profile.py

```python
def test_profile_lists_keep_first_seen_values_and_order(profile_app):
    client, _, _, _ = profile_app
    headers = register(client)
    values = {
        "skills": [" SQLite ", "Straße", "sqlite", " Python ", "STRASSE"],
        "interests": [" Testing ", "Backend", "testing", " APIs ", "BACKEND"],
    }
    expected = FULL | {
        "skills": ["SQLite", "Straße", "Python"],
        "interests": ["Testing", "Backend", "APIs"],
    }
    updated = client.patch(PROFILE, headers=headers, json=FULL | values)
    assert updated.status_code == 200
    assert updated.json() == expected
    reread = client.get(PROFILE, headers=headers)
    assert reread.status_code == 200
    assert reread.json() == expected
```

LR3-INT-10-R4: the coordinator accepted all six Batch B functions. Focused review confirmed the saved results and narrowed P07 to the list oracle in DT-07 / TR-0245. TR-0144 independently concerns DT-06 (phone and optional email). See [AC reconciliation](lr3-ac-reconciliation.md).
