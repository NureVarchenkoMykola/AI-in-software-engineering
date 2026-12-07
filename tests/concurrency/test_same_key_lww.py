from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from contextvars import ContextVar
from datetime import UTC, datetime, timedelta
from threading import Barrier, Event

import pytest
from fastapi.testclient import TestClient

from app.clock import Clock, format_utc
from app.config import AppConfig
from app.data import uow
from app.main import create_app
from app.services.profile import ProfileService

PROFILE = "/api/v1/students/me/profile"
FULL_PROFILE = {
    "full_name": "Original Student",
    "academic_group": "SE-01",
    "contact_email": "contact@example.org",
    "phone_number": "+380123456789",
    "skills": ["Python"],
    "interests": ["Backend"],
}


@pytest.mark.parametrize(("first", "second"), [("A", "B"), ("B", "A")], ids=["a-then-b", "b-then-a"])
def test_concurrent_patches_to_same_key_follow_commit_order(tmp_path, monkeypatch, first, second):
    db_path = tmp_path / "same-key.sqlite3"
    now = datetime(2026, 12, 4, tzinfo=UTC)
    monkeypatch.setattr("app.services.auth.monotonic", lambda: 0.0)
    values = {"A": "Student A", "B": "Student B"}
    operations_by_value = {value: operation for operation, value in values.items()}
    active_patch = ContextVar("active_patch", default=None)
    both_connections_open = Barrier(2, timeout=10)
    first_committed = Event()
    connections = {}
    successful_commits = []
    profile_patch = ProfileService.patch
    connect = uow.connect
    commit = uow.WriteTransaction.commit

    def label_patch(service, digest, changes):
        operation = operations_by_value[changes["full_name"]]
        token = active_patch.set(operation)
        try:
            return profile_patch(service, digest, changes)
        finally:
            active_patch.reset(token)

    @contextmanager
    def order_write_connections(path):
        with connect(path) as connection:
            operation = active_patch.get()
            if operation is not None:
                connections[operation] = connection
                both_connections_open.wait()
                # UoW starts BEGIN IMMEDIATE after this context yields the connection.
                if operation == second:
                    assert first_committed.wait(timeout=10), f"{first} did not commit"
            yield connection

    def observe_commit(transaction):
        commit(transaction)
        operation = active_patch.get()
        if operation is not None:
            assert transaction.connection is connections[operation]
            successful_commits.append(operation)
            if operation == first:
                first_committed.set()

    def stored_profile():
        with uow.read_transaction(db_path) as connection:
            return dict(connection.execute("SELECT * FROM student_profile").fetchone())

    with TestClient(create_app(AppConfig(db_path), clock=Clock(lambda: now))) as client:
        signup = client.post("/api/v1/auth/signup", json={
            "role": "Student",
            "email": "lww-student@example.org",
            "password": "Synthetic LWW Password",
        })
        assert signup.status_code == 201
        headers = {"Authorization": f"Bearer {signup.json()['token']}"}
        initial = client.patch(PROFILE, headers=headers, json=FULL_PROFILE)
        assert initial.status_code == 200
        assert initial.json() == FULL_PROFILE
        before = stored_profile()
        now += timedelta(seconds=1)

        monkeypatch.setattr(ProfileService, "patch", label_patch)
        monkeypatch.setattr(uow, "connect", order_write_connections)
        monkeypatch.setattr(uow.WriteTransaction, "commit", observe_commit)
        with ThreadPoolExecutor(max_workers=2) as pool:
            pending = {
                operation: pool.submit(client.patch, PROFILE, headers=headers, json={"full_name": value})
                for operation, value in values.items()
            }
            for operation, future in pending.items():
                response = future.result(timeout=25)
                assert response.status_code == 200
                assert response.json() == FULL_PROFILE | {"full_name": values[operation]}

        assert connections["A"] is not connections["B"]
        assert successful_commits == [first, second]
        final = client.get(PROFILE, headers=headers)
        assert final.status_code == 200
        assert final.json() == FULL_PROFILE | {"full_name": values[second]}
        assert stored_profile() == before | {
            "full_name": values[second],
            "updated_at": format_utc(now),
        }
