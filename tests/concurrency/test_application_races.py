from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from threading import Barrier

import pytest
from fastapi.testclient import TestClient

from app.clock import Clock, format_utc
from app.config import AppConfig
from app.data.uow import read_transaction, write_transaction
from app.main import create_app

NOW = datetime(2026, 6, 15, 12, tzinfo=UTC)


@pytest.fixture
def interview(tmp_path, monkeypatch):
    wall = [NOW]
    monkeypatch.setattr("app.services.auth.monotonic", lambda: (wall[0] - NOW).total_seconds())
    path = tmp_path / "candidate-race.sqlite3"
    with TestClient(create_app(AppConfig(path), clock=Clock(lambda: wall[0]))) as client:
        company = client.post("/api/v1/auth/signup", json={
            "role": "Company Representative", "company_name": "Example Race Company",
            "email": "race-company@example.org", "password": "Synthetic Race Company Password",
        })
        student = client.post("/api/v1/auth/signup", json={
            "role": "Student", "email": "race-student@example.org", "password": "Synthetic Race Student Password",
        })
        assert company.status_code == student.status_code == 201
        company_headers = {"Authorization": f"Bearer {company.json()['token']}"}
        student_headers = {"Authorization": f"Bearer {student.json()['token']}"}
        timestamp = format_utc(NOW)
        with write_transaction(path) as transaction:
            transaction.connection.execute(
                """INSERT INTO internship (id, company_id, status, title, deadline, created_at, updated_at)
                   SELECT 1, id, 'Published', 'Synthetic Race', '2026-06-30', ?, ? FROM company""",
                (timestamp, timestamp),
            )
            transaction.commit()
        created = client.post("/api/v1/internships/1/applications", headers=student_headers,
                              json={"initial_status": "Submitted"})
        assert created.status_code == 201
        reference = created.json()["application_reference"]
        company_url = f"/api/v1/companies/me/internships/1/candidates/{reference}/status-commands"
        student_url = f"/api/v1/students/me/applications/{reference}/status-commands"
        for expected, target in (("Submitted", "Under Review"), ("Under Review", "Interview")):
            response = client.post(
                company_url, headers=company_headers,
                json={"expected_status": expected, "target_status": target},
            )
            assert response.status_code == 200
        wall[0] += timedelta(seconds=1)
        yield client, path, {
            "Accepted": (company_url, company_headers),
            "Withdrawn": (student_url, student_headers),
        }


def _snapshot(path):
    with read_transaction(path) as connection:
        return tuple(
            [dict(row) for row in connection.execute(query)]
            for query in (
                "SELECT * FROM application ORDER BY id",
                "SELECT * FROM application_status_history ORDER BY id",
                "SELECT * FROM accepted_notification ORDER BY id",
            )
        )


@pytest.mark.parametrize("first", ["Accepted", "Withdrawn", None], ids=["accept-first", "withdraw-first", "race"])
def test_withdraw_accept_has_one_winner(interview, first):
    client, path, actors = interview
    before_rows, before_history, before_notices = _snapshot(path)
    assert before_rows[0]["status"] == "Interview" and before_notices == []

    def command(target):
        url, headers = actors[target]
        return client.post(url, headers=headers, json={"expected_status": "Interview", "target_status": target})

    if first is None:
        barrier = Barrier(2, timeout=10)

        def start_together(target):
            barrier.wait()
            return command(target)

        with ThreadPoolExecutor(max_workers=2) as pool:
            accepting = pool.submit(start_together, "Accepted")
            withdrawing = pool.submit(start_together, "Withdrawn")
            responses = [accepting.result(timeout=15), withdrawing.result(timeout=15)]
    else:
        winner = command(first)
        after_winner = _snapshot(path)
        other = "Withdrawn" if first == "Accepted" else "Accepted"
        responses = [winner, command(other)]
        assert _snapshot(path) == after_winner

    success, conflict = sorted(responses, key=lambda response: response.status_code)
    assert success.status_code == 200 and conflict.status_code == 409
    assert conflict.json()["code"] == "STALE_STATE"
    final = success.json()["application_status"]
    assert final in actors
    if first is not None:
        assert final == first
    timestamp = format_utc(NOW + timedelta(seconds=1))
    rows, history, notifications = _snapshot(path)
    original = before_rows[0]
    assert rows == [original | {"status": final, "updated_at": timestamp}]
    assert history[:-1] == before_history
    assert history[-1] == {
        "id": before_history[-1]["id"] + 1, "application_id": original["id"],
        "previous_status": "Interview", "new_status": final, "changed_at": timestamp,
        "initiator_role": "Company Representative" if final == "Accepted" else "Student",
    }
    assert notifications == (
        [{"id": 1, "application_id": original["id"], "created_at": timestamp, "read_at": None}]
        if final == "Accepted" else []
    )
