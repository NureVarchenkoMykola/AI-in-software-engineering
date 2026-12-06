"""Student application creation under API-09."""

from pathlib import Path
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Request, Response
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse
from fastapi.security import HTTPBearer
from pydantic import BaseModel, ConfigDict, Field

from app.api.auth import _invalid_request, _json_body
from app.api.dependencies import bearer_digest, require_roles
from app.api.errors import NO_STORE, AuthErrorResponse, AuthRoute, error_response
from app.api.internships import _not_found, _positive_id, _request_body
from app.services.applications import (
    ApplicationService,
    ApplyConflict,
    InitialApplicationStatus,
)
from app.services.auth import SignupService
from app.services.internships import InternshipNotFound

_APPLY_ERRORS = {
    "CLOSED": ("APPLY_CLOSED", "Практику закрито"),
    "DEADLINE_EXPIRED": ("APPLY_EXPIRED", "Дедлайн минув"),
    "ALREADY_ACCEPTED": ("APPLY_ACCEPTED", "Заявку вже прийнято"),
    "ACTIVE_APPLICATION": ("APPLY_ACTIVE", "Активна заявка існує"),
}


class ApplicationCreate(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    initial_status: InitialApplicationStatus


class StudentApplicationRepresentation(BaseModel):
    model_config = ConfigDict(extra="forbid")

    application_reference: Annotated[str, Field(pattern=r"^APP-[0-9]{6,19}$")]
    application_status: Literal[
        "Draft", "Submitted", "Under Review", "Interview", "Accepted", "Rejected", "Withdrawn"
    ]
    internship_id: Annotated[int, Field(gt=0, le=2**63 - 1)]
    internship_title: Annotated[str, Field(min_length=1, max_length=150)]
    company_name: Annotated[str, Field(min_length=1, max_length=200)]
    submitted_at: Annotated[str, Field(pattern="Z$", json_schema_extra={"format": "date-time"})] | None


def application_router(path: Path, auth: SignupService) -> APIRouter:
    service = ApplicationService(path, auth)
    router = APIRouter(
        prefix="/api/v1/internships",
        route_class=AuthRoute,
        dependencies=[
            Depends(HTTPBearer(auto_error=False)),
            Depends(require_roles(auth, "Student")),
        ],
    )

    @router.post(
        "/{internship_id}/applications", operation_id="createApplication", status_code=201,
        response_model=StudentApplicationRepresentation,
        responses={
            code: {"model": AuthErrorResponse} for code in (400, 401, 403, 404, 409, 413, 415, 422, 500)
        },
        openapi_extra=_request_body(ApplicationCreate),
    )
    async def create_application(internship_id: str, request: Request, response: Response):
        identifier = _positive_id(internship_id)
        if identifier is None:
            return _invalid_request()
        payload = await _json_body(request)
        if isinstance(payload, JSONResponse):
            return payload
        try:
            await run_in_threadpool(service.check_visible, identifier)
        except InternshipNotFound:
            return _not_found()
        if request.query_params:
            return _invalid_request()
        try:
            command = ApplicationCreate.model_validate(payload)
        except ValueError:
            return _invalid_request()
        try:
            result = await run_in_threadpool(
                service.create, bearer_digest(request), identifier, command.initial_status
            )
        except InternshipNotFound:
            return _not_found()
        except ApplyConflict as error:
            code, message = _APPLY_ERRORS[error.reason]
            return error_response(409, code, message)
        response.headers.update(NO_STORE)
        return result

    return router
