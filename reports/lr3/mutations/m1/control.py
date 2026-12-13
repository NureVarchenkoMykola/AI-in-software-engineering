import json
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path.cwd()))

from fastapi.testclient import TestClient
from app.clock import Clock, format_utc
from app.config import AppConfig
from app.data.uow import read_transaction
from app.main import create_app
from app.services.auth import SignupService

COMPANY = "/api/v1/companies/me/internships"
MODERATION = "/api/v1/moderation/internships"
AUTH = "/api/v1/auth"

START = datetime(2026, 12, 4, tzinfo=UTC)
PASSWORD = "Synthetic Review Password"
ADMIN = "admin@example.org"

FULL = {
    "title": "Backend",
    "direction": "Software",
    "technology_stack": ["Python", "SQL"],
    "description": "Training",
    "responsibilities": "Build an API",
    "requirements": "Python",
    "places": 2,
    "location": "Kyiv",
    "work_format": "Remote",
    "duration": "4 weeks",
    "mentor_contact": "Synthetic mentor",
    "deadline": "2027-01-01",
}


def snapshot(path, identifier):
    with read_transaction(path) as connection:
        row = dict(connection.execute(
            "SELECT * FROM internship WHERE id = ?",
            (identifier,),
        ).fetchone())
        history = [tuple(item) for item in connection.execute(
            "SELECT * FROM internship_status_history "
            "WHERE internship_id = ? ORDER BY id",
            (identifier,),
        )]
        return row, history


def require_status(response, expected, stage):
    assert response.status_code == expected, (
        f"{stage}: expected {expected}, got {response.status_code}"
    )


def run_case(mode, scenario):
    wall = [START]
    clock = Clock(lambda: wall[0])

    def tick():
        wall[0] += timedelta(seconds=1)

    with TemporaryDirectory(prefix="lr3-m1-") as directory:
        path = Path(directory) / "control.sqlite3"

        with patch(
            "app.services.auth.monotonic",
            lambda: (wall[0] - START).total_seconds(),
        ):
            with TestClient(
                create_app(AppConfig(path), clock=clock)
            ) as client:

                health = client.get("/health")
                require_status(health, 200, "health")
                assert health.json() == {"status": "ok"}

                with read_transaction(path) as connection:
                    journal = connection.execute(
                        "PRAGMA journal_mode"
                    ).fetchone()[0]
                    assert journal.lower() == "delete"

                signup = client.post(
                    f"{AUTH}/signup",
                    json={
                        "email": "company@example.org",
                        "password": PASSWORD,
                        "role": "Company Representative",
                        "company_name": "Example Company",
                    },
                )
                require_status(signup, 201, "company signup")
                company = {
                    "Authorization": f"Bearer {signup.json()['token']}"
                }

                staff = SignupService(path, clock)
                staff.bootstrap(ADMIN, PASSWORD)
                staff.provision_staff(
                    ADMIN, PASSWORD,
                    "moderator@example.org", PASSWORD,
                    "Moderator",
                )

                login = client.post(
                    f"{AUTH}/login",
                    json={
                        "email": "moderator@example.org",
                        "password": PASSWORD,
                    },
                )
                require_status(login, 200, "moderator login")
                moderator = {
                    "Authorization": f"Bearer {login.json()['token']}"
                }

                tick()
                created = client.post(
                    COMPANY, headers=company, json=FULL
                )
                require_status(created, 201, "create draft")
                identifier = created.json()["internship_id"]

                company_url = f"{COMPANY}/{identifier}"
                moderation_url = f"{MODERATION}/{identifier}"

                def send(expected):
                    return client.post(
                        f"{company_url}/commands",
                        headers=company,
                        json={
                            "action": "send_for_review",
                            "expected_status": expected,
                        },
                    )

                def moderate(action, revision, comment=None):
                    payload = {
                        "action": action,
                        "review_revision": revision,
                    }
                    if action == "reject":
                        payload["comment"] = comment
                    return client.post(
                        f"{moderation_url}/commands",
                        headers=moderator,
                        json=payload,
                    )

                tick()
                sent = send("Draft")
                require_status(sent, 200, "send revision 1")
                assert sent.json()["status"] == "Pending Review"

                first_pending = snapshot(path, identifier)
                assert first_pending[0]["review_revision"] == 1

                tick()
                rejected = moderate(
                    "reject", 1, "Initial rejection"
                )
                require_status(rejected, 200, "reject revision 1")
                assert rejected.json()["resulting_status"] == "Rejected"

                first_rejected = snapshot(path, identifier)
                assert first_rejected[0]["status"] == "Rejected"
                assert first_rejected[0]["review_revision"] == 1
                assert first_rejected[0]["last_rejection_comment"] == (
                    "Initial rejection"
                )
                assert json.loads(
                    first_rejected[0]["last_rejected_snapshot"]
                ) == FULL

                tick()
                edited = client.patch(
                    company_url,
                    headers=company,
                    json={"places": 3},
                )
                require_status(edited, 200, "edit places")

                tick()
                resent = send("Rejected")
                require_status(resent, 200, "send revision 2")
                assert resent.json()["status"] == "Pending Review"

                before = snapshot(path, identifier)
                assert before[0]["status"] == "Pending Review"
                assert before[0]["review_revision"] == 2
                assert before[0]["places"] == 3
                assert len(before[1]) == 4

                assert before[0]["last_rejected_snapshot"] == (
                    first_rejected[0]["last_rejected_snapshot"]
                )

                view = client.get(
                    moderation_url, headers=moderator
                )
                require_status(view, 200, "moderator view")
                assert view.json()["review_revision"] == 2
                assert view.json()["status"] == "Pending Review"

                tick()

                if scenario == "stale-reject":
                    response = moderate(
                        "reject", 1, "Stale rejection marker"
                    )
                    expected = 200 if mode == "m1" else 409
                elif scenario == "unknown-revision":
                    response = moderate(
                        "reject", 3, "Unknown revision marker"
                    )
                    expected = 404
                elif scenario == "stale-approve":
                    response = moderate("approve", 1)
                    expected = 409
                else:
                    raise AssertionError("Unknown scenario")

                after = snapshot(path, identifier)

                print(
                    f"{scenario}: HTTP {response.status_code}; "
                    f"expected={expected}; "
                    f"status={after[0]['status']}; "
                    f"revision={after[0]['review_revision']}; "
                    f"history={len(before[1])}->{len(after[1])}; "
                    f"snapshot_equal={before == after}",
                    flush=True,
                )

                require_status(response, expected, scenario)

                if expected == 200:
                    assert response.json() == {
                        "internship_id": identifier,
                        "action": "reject",
                        "resulting_status": "Rejected",
                    }
                    assert after[0]["status"] == "Rejected"
                    assert after[0]["review_revision"] == 2
                    assert after[0]["places"] == 3
                    assert after[0]["last_rejection_comment"] == (
                        "Stale rejection marker"
                    )
                    assert json.loads(
                        after[0]["last_rejected_snapshot"]
                    ) == {**FULL, "places": 3}
                    assert after[0]["updated_at"] == format_utc(wall[0])
                    assert len(after[1]) == len(before[1]) + 1
                    assert after[1][:-1] == before[1]

                    with read_transaction(path) as connection:
                        event = tuple(connection.execute(
                            "SELECT previous_status, new_status, "
                            "changed_at, initiator_role "
                            "FROM internship_status_history "
                            "WHERE internship_id = ? "
                            "ORDER BY id DESC LIMIT 1",
                            (identifier,),
                        ).fetchone())

                    assert event == (
                        "Pending Review",
                        "Rejected",
                        format_utc(wall[0]),
                        "Moderator",
                    )
                    print("Mutation effect: confirmed")
                else:
                    if expected == 409:
                        assert response.json()["code"] == "STALE_REVIEW"
                    assert after == before
                    print("Full row and history unchanged: PASS")

                print(f"{scenario}: PASS")


if __name__ == "__main__":
    assert len(sys.argv) == 2
    mode = sys.argv[1]
    assert mode in {"r0", "m1"}

    print(f"Control mode: {mode}")

    for scenario in (
        "stale-reject",
        "unknown-revision",
        "stale-approve",
    ):
        run_case(mode, scenario)

    print("ALL CONTROLS PASSED")
