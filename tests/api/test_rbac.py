from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Annotated

import pytest
from fastapi import APIRouter, Depends
from fastapi.testclient import TestClient

from app.api.dependencies import require_roles
from app.api.errors import AuthRoute
from app.clock import Clock
from app.config import AppConfig
from app.main import create_app
from app.services.auth import AuthContext, SignupService

START = datetime(2026, 12, 4, tzinfo=UTC)
PASSWORD = "Synthetic Test Password"


@pytest.fixture
def protected_app(tmp_path: Path):
    readings = [START]
    clock = Clock(lambda: readings[0])
    path = tmp_path / "roles.sqlite3"
    app = create_app(AppConfig(path), clock=clock)
    service = SignupService(path, clock)
    student_only = require_roles(service, "Student")
    router = APIRouter(route_class=AuthRoute)

    @router.get("/test/student")
    def endpoint(context: Annotated[AuthContext, Depends(student_only)]) -> dict[str, str]:
        return {"role": context.role}

    app.include_router(router)
    with TestClient(app) as client:
        service.bootstrap("admin@example.org", PASSWORD)
        service.provision_staff(
            "admin@example.org", PASSWORD, "moderator@example.org", PASSWORD, "Moderator"
        )
        yield client, readings


@pytest.mark.parametrize(
    "role, expected", [("Student", 200), ("Company Representative", 403), ("Moderator", 403)]
)
def test_rbac_authenticates_all_product_roles_and_denies_wrong_roles(protected_app, role, expected):
    client, _ = protected_app
    if role == "Moderator":
        response = client.post(
            "/api/v1/auth/login", json={"email": "moderator@example.org", "password": PASSWORD}
        )
        assert response.status_code == 200
    else:
        payload = {"email": "public@example.org", "password": PASSWORD, "role": role}
        if role == "Company Representative":
            payload["company_name"] = "Synthetic employer"
        response = client.post("/api/v1/auth/signup", json=payload)
        assert response.status_code == 201
    assert response.json()["role"] == role
    assert client.get("/test/student").status_code == 401
    protected = client.get(
        "/test/student", headers={"Authorization": f"Bearer {response.json()['token']}"}
    )
    assert protected.status_code == expected
    if expected == 403:
        assert protected.json()["code"] == "ROLE_FORBIDDEN"
        assert "www-authenticate" not in protected.headers


def test_expiry_exact_boundary_revocation_and_admin_exclusion(protected_app):
    client, readings = protected_app
    admin = client.post(
        "/api/v1/auth/login", json={"email": "admin@example.org", "password": PASSWORD}
    )
    assert admin.status_code == 401
    result = client.post(
        "/api/v1/auth/signup",
        json={"email": "student@example.org", "password": PASSWORD, "role": "Student"},
    ).json()
    headers = {"Authorization": f"Bearer {result['token']}"}
    readings[0] = START + timedelta(hours=24, microseconds=-1)
    assert client.get("/test/student", headers=headers).status_code == 200
    readings[0] = START + timedelta(hours=24)
    assert client.get("/test/student", headers=headers).status_code == 401
    assert client.post("/api/v1/auth/logout", headers=headers).status_code == 401


def test_clock_regression_fails_closed_for_read_and_logout(protected_app):
    client, readings = protected_app
    result = client.post(
        "/api/v1/auth/signup",
        json={"email": "student@example.org", "password": PASSWORD, "role": "Student"},
    ).json()
    headers = {"Authorization": f"Bearer {result['token']}"}
    assert client.get("/test/student", headers=headers).status_code == 200
    readings[0] = START - timedelta(minutes=1)
    for response in (
        client.get("/test/student", headers=headers),
        client.post("/api/v1/auth/logout", headers=headers),
    ):
        assert response.status_code == 500
        assert response.json()["code"] == "CLOCK_UNSAFE"
