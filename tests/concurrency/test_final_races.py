from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from threading import Barrier

import pytest
from fastapi.testclient import TestClient

from app.clock import Clock, format_utc
from app.config import AppConfig
from app.data.history import insert_internship_event
from app.data.uow import read_transaction, write_transaction
from app.main import create_app

NOW = datetime(2026, 12, 4, tzinfo=UTC)


@pytest.mark.parametrize("ordering", ["close-first", "submit-first", "concurrent"])
def test_ct05_effects_in_both_history_tables(tmp_path, ordering):
    path = tmp_path / "ct05.sqlite"
    with TestClient(create_app(AppConfig(path), clock=Clock(lambda: NOW))) as client:
        company = client.post("/api/v1/auth/signup", json={
            "role": "Company Representative", "company_name": "Synthetic CT Company",
            "email": "ct-company@example.org", "password": "Synthetic CT Password",
        })
        student = client.post("/api/v1/auth/signup", json={
            "role": "Student", "email": "ct-student@example.org", "password": "Synthetic CT Password",
        })
        assert company.status_code == student.status_code == 201
        company_headers = {"Authorization": f"Bearer {company.json()['token']}"}
        student_headers = {"Authorization": f"Bearer {student.json()['token']}"}
        timestamp = format_utc(NOW)
        with write_transaction(path) as transaction:
            connection = transaction.connection
            connection.execute(
                """INSERT INTO internship (id, company_id, status, title, deadline, created_at, updated_at)
                   SELECT 1, id, 'Published', 'Synthetic CT', '2026-12-04', ?, ? FROM company""",
                (timestamp, timestamp),
            )
            insert_internship_event(connection, 1, "Pending Review", "Published", timestamp, "Moderator")
            transaction.commit()
        draft = client.post("/api/v1/internships/1/applications", headers=student_headers,
                            json={"initial_status": "Draft"})
        assert draft.status_code == 201
        reference = draft.json()["application_reference"]

        def close():
            return client.post("/api/v1/companies/me/internships/1/commands", headers=company_headers,
                               json={"action": "close", "expected_status": "Published"})

        def submit():
            return client.post(
                f"/api/v1/students/me/applications/{reference}/status-commands", headers=student_headers,
                json={"expected_status": "Draft", "target_status": "Submitted"},
            )

        if ordering == "concurrent":
            barrier = Barrier(2, timeout=10)

            def start(operation):
                barrier.wait()
                return operation()

            with ThreadPoolExecutor(max_workers=2) as pool:
                close_future = pool.submit(start, close)
                submit_future = pool.submit(start, submit)
                closed, submitted = close_future.result(timeout=15), submit_future.result(timeout=15)
        elif ordering == "close-first":
            closed, submitted = close(), submit()
            assert submitted.status_code == 409
        else:
            submitted, closed = submit(), close()
            assert submitted.status_code == 200
        assert closed.status_code == 200 and submitted.status_code in (200, 409)
        succeeded = submitted.status_code == 200
        if not succeeded:
            assert submitted.json()["code"] == "APPLY_CLOSED"
        with read_transaction(path) as connection:
            assert connection.execute("SELECT status FROM internship").fetchone()[0] == "Closed"
            assert tuple(connection.execute("SELECT status, submitted_at FROM application").fetchone()) == (
                ("Submitted", timestamp) if succeeded else ("Draft", None)
            )
            assert [tuple(row) for row in connection.execute(
                "SELECT previous_status, new_status FROM internship_status_history ORDER BY id",
            )] == [("Pending Review", "Published"), ("Published", "Closed")]
            assert [tuple(row) for row in connection.execute(
                "SELECT previous_status, new_status FROM application_status_history ORDER BY id",
            )] == ([(None, "Draft"), ("Draft", "Submitted")] if succeeded else [(None, "Draft")])
