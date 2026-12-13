from datetime import UTC, datetime, timedelta
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path.cwd()))

from app.clock import Clock
from app.config import AppConfig
from app.data.uow import read_transaction
from app.main import create_app


PROFILE_URL = "/api/v1/students/me/profile"
START = datetime(2026, 12, 4, tzinfo=UTC)
PHONE = "+380501234567"


def profile_row(path):
    with read_transaction(path) as connection:
        rows = connection.execute("SELECT * FROM student_profile ORDER BY student_id").fetchall()
        journal_mode = connection.execute("PRAGMA journal_mode").fetchone()[0]
    assert len(rows) == 1
    assert journal_mode == "delete"
    return dict(rows[0])


def qualify(mode):
    wall = [START]
    with TemporaryDirectory(prefix="lr3-m2-control-") as directory:
        db = Path(directory) / "control.sqlite3"
        clock = Clock(lambda: wall[0])
        with patch("app.services.auth.monotonic", lambda: (wall[0] - START).total_seconds()):
            with TestClient(create_app(AppConfig(db), clock=clock)) as client:
                health = client.get("/health")
                assert health.status_code == 200
                signup = client.post(
                    "/api/v1/auth/signup",
                    json={"email": "m2-student@example.org", "password": "Synthetic Profile Password", "role": "Student"},
                )
                assert signup.status_code == 201
                headers = {"Authorization": f"Bearer {signup.json()['token']}"}
                before = client.get(PROFILE_URL, headers=headers)
                assert before.status_code == 200
                before_api = before.json()
                before_db = profile_row(db)
                empty = {"full_name": None, "academic_group": None, "phone_number": None}
                assert {field: before_api[field] for field in empty} == empty
                assert {field: before_db[field] for field in empty} == empty

                wall[0] += timedelta(seconds=1)
                rejected = client.patch(PROFILE_URL, headers=headers, json={"phone_number": PHONE})
                assert rejected.status_code == 422
                assert rejected.json()["code"] == "PROFILE_INCOMPLETE"
                after = client.get(PROFILE_URL, headers=headers)
                assert after.status_code == 200
                after_api = after.json()
                after_db = profile_row(db)
                changed = sorted(field for field in before_db if before_db[field] != after_db[field])
                expected_time = wall[0].strftime("%Y-%m-%dT%H:%M:%S.%fZ")

                data = {
                    "mode": mode,
                    "health_http": health.status_code,
                    "patch_http": rejected.status_code,
                    "patch_code": rejected.json()["code"],
                    "api_phone_before": before_api["phone_number"],
                    "api_phone_after": after_api["phone_number"],
                    "sqlite_phone_before": before_db["phone_number"],
                    "sqlite_phone_after": after_db["phone_number"],
                    "updated_at_before": before_db["updated_at"],
                    "updated_at_after": after_db["updated_at"],
                    "controlled_write_time": expected_time,
                    "api_equal": after_api == before_api,
                    "sqlite_row_equal": after_db == before_db,
                    "sqlite_changed_fields": changed,
                    "journal_mode": "delete",
                }
                print(json.dumps(data, indent=2), flush=True)

                if mode == "r0":
                    assert after_api == before_api
                    assert after_db == before_db
                else:
                    assert after_api == before_api | {"phone_number": PHONE}
                    assert after_db == before_db | {"phone_number": PHONE, "updated_at": expected_time}
                    assert changed == ["phone_number", "updated_at"]


if __name__ == "__main__":
    assert len(sys.argv) == 2 and sys.argv[1] in {"r0", "mutation"}
    qualify(sys.argv[1])
