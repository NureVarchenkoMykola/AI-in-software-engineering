from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier

import pytest
from test_application_status import COMMAND
from test_application_status import draft as draft
from test_applications import application_app as application_app
from test_applications import register, stored

from app.clock import format_utc
from app.data.uow import write_transaction


def _submit(draft):
    client, _, _, student, _, _, url = draft
    response = client.post(url, headers=student, json=COMMAND)
    assert response.status_code == 200
    return response.json()


@pytest.mark.parametrize("status", ["Submitted", "Under Review", "Interview"])
@pytest.mark.parametrize("closed", [False, True])
def test_withdraw_preserves_identity_and_submitted_at_after_expiry(draft, status, closed):
    client, path, _, student, wall, identifier, url = draft
    submitted = _submit(draft)
    with write_transaction(path) as transaction:
        transaction.connection.execute("UPDATE application SET status = ?", (status,))
        if closed:
            transaction.connection.execute("UPDATE internship SET status = 'Closed' WHERE id = ?", (identifier,))
        transaction.commit()
    before_rows, before_history = stored(path)
    wall[0] += timedelta(seconds=1)
    payload = {"expected_status": status, "target_status": "Withdrawn"}
    response = client.post(url, headers=student, json=payload)
    assert response.status_code == 200 and response.headers["cache-control"] == "no-store"
    assert response.json() == submitted | {"application_status": "Withdrawn"}
    rows, history = stored(path)
    timestamp = format_utc(wall[0])
    assert rows == [before_rows[0] | {"status": "Withdrawn", "updated_at": timestamp}]
    assert history[:-1] == before_history
    assert history[-1] == {
        "id": before_history[-1]["id"] + 1, "application_id": rows[0]["id"],
        "previous_status": status, "new_status": "Withdrawn", "changed_at": timestamp,
        "initiator_role": "Student",
    }
    repeat = client.post(url, headers=student, json=payload)
    assert repeat.status_code == 409 and repeat.json()["code"] == "STALE_STATE"
    assert stored(path) == (rows, history)


@pytest.mark.parametrize("status", ["Accepted", "Rejected", "Withdrawn"])
def test_withdraw_rejects_terminal_state(draft, status):
    client, path, _, student, _, _, url = draft
    _submit(draft)
    with write_transaction(path) as transaction:
        transaction.connection.execute("UPDATE application SET status = ?", (status,))
        transaction.commit()
    before = stored(path)
    response = client.post(url, headers=student, json={
        "expected_status": status, "target_status": "Withdrawn",
    })
    assert response.status_code == 409 and response.json()["code"] == "STATE_CONFLICT"
    assert stored(path) == before


def test_concurrent_withdraw_commits_one_event(draft):
    client, path, _, student, _, _, url = draft
    _submit(draft)
    barrier = Barrier(2, timeout=10)

    def withdraw():
        barrier.wait()
        return client.post(url, headers=student, json={
            "expected_status": "Submitted", "target_status": "Withdrawn",
        })

    with ThreadPoolExecutor(max_workers=2) as pool:
        requests = [pool.submit(withdraw) for _ in range(2)]
        success, stale = sorted((request.result() for request in requests), key=lambda r: r.status_code)
    assert success.status_code == 200
    assert stale.status_code == 409 and stale.json()["code"] == "STALE_STATE"
    rows, history = stored(path)
    assert rows[0]["status"] == "Withdrawn"
    assert [event["new_status"] for event in history] == ["Draft", "Submitted", "Withdrawn"]


def test_withdraw_history_failure_rolls_back_status(draft):
    client, path, _, student, _, _, url = draft
    _submit(draft)
    before = stored(path)
    with write_transaction(path) as transaction:
        transaction.connection.execute("""
            CREATE TRIGGER reject_withdraw_history BEFORE INSERT ON application_status_history
            WHEN NEW.new_status = 'Withdrawn'
            BEGIN SELECT RAISE(ABORT, 'synthetic history failure'); END
        """)
        transaction.commit()
    response = client.post(url, headers=student, json={
        "expected_status": "Submitted", "target_status": "Withdrawn",
    })
    assert response.status_code == 500 and response.json()["code"] == "INTERNAL_ERROR"
    assert "synthetic history failure" not in response.text
    assert stored(path) == before


def test_withdraw_requires_owned_application_and_current_state(draft):
    client, path, company, student, _, _, url = draft
    _submit(draft)
    other = register(client, "withdraw-other@example.org", "Student")
    before = stored(path)
    payload = {"expected_status": "Submitted", "target_status": "Withdrawn"}
    assert client.post(url, json=payload).status_code == 401
    assert client.post(url, headers=company, json=payload).status_code == 403
    assert client.post(url, headers=other, json=payload).status_code == 404
    assert client.post(url, headers=student, json=payload | {"extra": True}).status_code == 422
    stale = client.post(url, headers=student, json=payload | {"expected_status": "Interview"})
    assert stale.status_code == 409 and stale.json()["code"] == "STALE_STATE"
    assert stored(path) == before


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
