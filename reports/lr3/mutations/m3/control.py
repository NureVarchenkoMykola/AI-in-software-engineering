from datetime import UTC, datetime, timedelta
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path.cwd()))

from fastapi.testclient import TestClient
from app.clock import Clock
from app.config import AppConfig
from app.data.uow import read_transaction
from app.main import create_app

assert len(sys.argv) == 2
mode = sys.argv[1]
assert mode in ("r0", "mutation")

URL = "/api/v1/companies/me/internships"
start = datetime(2026, 12, 4, tzinfo=UTC)
wall = [start]

print("Control mode:", mode)

with TemporaryDirectory(prefix="sim-lr3-control-") as directory:
    db = Path(directory) / "control.sqlite"
    clock = Clock(lambda: wall[0])

    with patch(
        "app.services.auth.monotonic",
        side_effect=lambda: (wall[0] - start).total_seconds(),
    ):
        with TestClient(
            create_app(AppConfig(db), clock=clock)
        ) as client:
            response = client.get("/health")
            assert response.status_code == 200
            print("Startup: HTTP 200")

            signup = client.post(
                "/api/v1/auth/signup",
                json={
                    "email": "company@example.org",
                    "password": "SyntheticPass!123",
                    "role": "Company Representative",
                    "company_name": "Example Company",
                },
            )
            assert signup.status_code == 201
            print("Company signup: HTTP 201")

            headers = {
                "Authorization": f"Bearer {signup.json()['token']}"
            }

            ids = []

            for title in (
                "Backend Internship",
                "O'Brien Internship",
            ):
                wall[0] += timedelta(seconds=1)

                post = client.post(
                    URL,
                    headers=headers,
                    json={"title": title},
                )
                assert post.status_code == 201
                created = post.json()

                identifier = created["internship_id"]
                assert type(identifier) is int
                assert identifier > 0
                assert identifier not in ids
                ids.append(identifier)

                get = client.get(
                    f"{URL}/{identifier}",
                    headers=headers,
                )
                assert get.status_code == 200
                retrieved = get.json()

                assert retrieved["internship_id"] == identifier
                assert created["status"] == "Draft"
                assert retrieved["status"] == "Draft"

                with read_transaction(db) as connection:
                    row = connection.execute(
                        "SELECT title FROM internship WHERE id = ?",
                        (identifier,),
                    ).fetchone()
                    assert row is not None
                    stored_title = row[0]

                expected = title
                if mode == "mutation":
                    expected = title.replace("\u0027", "\u2019")

                values = (
                    created["title"],
                    retrieved["title"],
                    stored_title,
                )

                print("Input:", ascii(title))
                print("POST:", post.status_code, ascii(values[0]))
                print("GET:", get.status_code, ascii(values[1]))
                print("SQLite:", ascii(values[2]))
                print("ID:", identifier)
                print("Status: Draft")
                print("Expected:", ascii(expected))

                assert values == (expected, expected, expected)

                if "'" in title:
                    print(
                        "Input codepoint:",
                        f"U+{ord(title[1]):04X}",
                    )
                    for label, value in zip(
                        ("POST", "GET", "SQLite"), values
                    ):
                        print(
                            label,
                            "codepoint:",
                            f"U+{ord(value[1]):04X}",
                        )

                    assert all(
                        (value != title) == (mode == "mutation")
                        for value in values
                    )

                print("CASE PASS")

print("QUALIFICATION PASS")
