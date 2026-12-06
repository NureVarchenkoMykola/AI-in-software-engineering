"""Student dashboard and Accepted notification commands."""

from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse
from fastapi.security import HTTPBearer
from pydantic import BaseModel, ConfigDict, Field

from app.api.applications import StudentApplicationRepresentation
from app.api.dependencies import bearer_digest, require_roles
from app.api.errors import NO_STORE, AuthErrorResponse, AuthRoute, error_response
from app.api.http import not_found, positive_id
from app.services.auth import SignupService
from app.services.notifications import (
    NotificationInputInvalid,
    NotificationNotFound,
    NotificationService,
)

_MAX_ID = 2**63 - 1
_DASHBOARD = "/api/v1/students/me/dashboard"
_MARK_READ = "/api/v1/students/me/notifications/{notification_id}/mark-read"


class NotificationRepresentation(BaseModel):
    model_config = ConfigDict(extra="forbid")

    notification_id: Annotated[int, Field(gt=0, le=_MAX_ID)]
    application_reference: Annotated[str, Field(min_length=10, max_length=23, pattern=r"^APP-[0-9]{6,19}$")]
    internship_title: Annotated[str, Field(min_length=1, max_length=150)]
    application_details_url: Annotated[str, Field(min_length=1)]


class DashboardRepresentation(BaseModel):
    model_config = ConfigDict(extra="forbid")

    applications: list[StudentApplicationRepresentation]
    unread_count: Annotated[int, Field(ge=0)]
    latest_unread: NotificationRepresentation | None


class NotificationReadResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    notification_id: Annotated[int, Field(gt=0, le=_MAX_ID)]
    read_at: Annotated[str, Field(min_length=1, pattern="Z$", json_schema_extra={"format": "date-time"})]


def _invalid_request() -> JSONResponse:
    return error_response(422, "VALIDATION_ERROR", "Некоректні вхідні дані")


async def _has_unexpected_input(request: Request) -> bool:
    if request.query_params:
        return True
    async for chunk in request.stream():
        if chunk:
            return True
    return False


def notification_router(path: Path, auth: SignupService) -> APIRouter:
    service = NotificationService(path, auth)
    router = APIRouter(
        route_class=AuthRoute,
        dependencies=[Depends(HTTPBearer(auto_error=False)), Depends(require_roles(auth, "Student"))],
    )

    @router.get(
        _DASHBOARD,
        operation_id="getDashboard",
        response_model=DashboardRepresentation,
        responses={code: {"model": AuthErrorResponse} for code in (401, 403, 422, 500)},
    )
    async def get_dashboard(request: Request, response: Response):
        if await _has_unexpected_input(request):
            return _invalid_request()
        result = await run_in_threadpool(service.dashboard, bearer_digest(request))
        response.headers.update(NO_STORE)
        return result

    @router.post(
        _MARK_READ,
        operation_id="markNotificationRead",
        response_model=NotificationReadResult,
        responses={code: {"model": AuthErrorResponse} for code in (401, 403, 404, 422, 500)},
        openapi_extra={"parameters": [{
            "name": "notification_id", "in": "path", "required": True,
            "schema": {"type": "integer", "minimum": 1, "maximum": _MAX_ID},
        }]},
    )
    async def mark_read(request: Request, response: Response):
        raw_identifier = request.path_params["notification_id"]
        identifier = positive_id(raw_identifier)
        if identifier is None or raw_identifier != str(identifier):
            return _invalid_request()
        try:
            result = await run_in_threadpool(
                service.mark_read, bearer_digest(request), identifier,
                unexpected_input=await _has_unexpected_input(request),
            )
        except NotificationNotFound:
            return not_found()
        except NotificationInputInvalid:
            return _invalid_request()
        response.headers.update(NO_STORE)
        return result

    return router
