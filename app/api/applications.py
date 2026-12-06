"""Student application workflows and the company candidate projection."""

import re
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
from app.api.http import not_found, positive_id, request_body
from app.domain import ApplyBlockReason
from app.services.applications import (
    ApplicationNotFound,
    ApplicationService,
    ApplicationStateConflict,
    ApplyConflict,
    CandidateInputInvalid,
    InitialApplicationStatus,
)
from app.services.auth import AuthContext, SignupService
from app.services.internships import InternshipNotFound

_APPLY_ERRORS = {
    "CLOSED": ("APPLY_CLOSED", "Практику закрито"),
    "DEADLINE_EXPIRED": ("APPLY_EXPIRED", "Дедлайн минув"),
    "ALREADY_ACCEPTED": ("APPLY_ACCEPTED", "Заявку вже прийнято"),
    "ACTIVE_APPLICATION": ("APPLY_ACTIVE", "Активна заявка існує"),
}
_REFERENCE = r"^APP-[0-9]{6,19}$"
_OWN_APPLICATIONS = "/api/v1/students/me/applications"
_OWN_APPLICATION = _OWN_APPLICATIONS + "/{reference}"
_COMPANY_CANDIDATES = "/api/v1/companies/me/internships/{internship_id}/candidates"
ApplicationStatus = Literal[
    "Draft", "Submitted", "Under Review", "Interview", "Accepted", "Rejected", "Withdrawn"
]


class ApplicationCreate(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    initial_status: InitialApplicationStatus


class StudentApplicationStatusCommand(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    expected_status: ApplicationStatus
    target_status: ApplicationStatus


class CompanyApplicationStatusCommand(StudentApplicationStatusCommand):
    pass


class StudentApplicationRepresentation(BaseModel):
    model_config = ConfigDict(extra="forbid")

    application_reference: Annotated[str, Field(pattern=_REFERENCE)]
    application_status: ApplicationStatus
    internship_id: Annotated[int, Field(gt=0, le=2**63 - 1)]
    internship_title: Annotated[str, Field(min_length=1, max_length=150)]
    company_name: Annotated[str, Field(min_length=1, max_length=200)]
    submitted_at: Annotated[str, Field(pattern="Z$", json_schema_extra={"format": "date-time"})] | None


class HistoryEvent(BaseModel):
    model_config = ConfigDict(extra="forbid")

    new_status: ApplicationStatus
    changed_at: Annotated[str, Field(pattern="Z$", json_schema_extra={"format": "date-time"})]
    initiator_role: Literal["Student", "Company Representative"]


class StudentApplicationDetails(StudentApplicationRepresentation):
    history: list[HistoryEvent]
    can_submit: bool
    submit_block_reason: ApplyBlockReason | Literal["NOT_DRAFT"] | None


class CandidateRepresentation(BaseModel):
    model_config = ConfigDict(extra="forbid")

    full_name: Annotated[str, Field(min_length=1, max_length=150)] | None
    application_reference: Annotated[str, Field(pattern=_REFERENCE, min_length=10, max_length=23)]
    application_status: Literal["Submitted", "Under Review", "Interview", "Accepted", "Rejected", "Withdrawn"]
    skills: Annotated[list[Annotated[str, Field(min_length=1, max_length=100)]], Field(max_length=50)]
    interests: Annotated[list[Annotated[str, Field(min_length=1, max_length=100)]], Field(max_length=50)]
    contact_email: Annotated[
        str, Field(min_length=1, max_length=254, json_schema_extra={"format": "email"})
    ] | None
    phone_number: Annotated[str, Field(min_length=1, max_length=32)] | None


class CandidatesResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    candidates: list[CandidateRepresentation]
    withdrawn_history: list[CandidateRepresentation]


def _valid_reference(reference: str) -> bool:
    if not re.fullmatch(_REFERENCE, reference):
        return False
    identifier = int(reference[4:])
    return 0 < identifier <= 2**63 - 1 and reference == f"APP-{identifier:06d}"


async def _has_body(request: Request) -> bool:
    async for chunk in request.stream():
        if chunk:
            return True
    return False


def application_router(path: Path, auth: SignupService) -> APIRouter:
    service = ApplicationService(path, auth)
    authorize_student = require_roles(auth, "Student")
    router = APIRouter(
        route_class=AuthRoute,
        dependencies=[
            Depends(HTTPBearer(auto_error=False)),
            Depends(authorize_student),
        ],
    )

    @router.post(
        "/api/v1/internships/{internship_id}/applications",
        operation_id="createApplication", status_code=201,
        response_model=StudentApplicationRepresentation,
        responses={
            code: {"model": AuthErrorResponse} for code in (400, 401, 403, 404, 409, 413, 415, 422, 500)
        },
        openapi_extra=request_body(ApplicationCreate),
    )
    async def create_application(internship_id: str, request: Request, response: Response):
        identifier = positive_id(internship_id)
        if identifier is None:
            return _invalid_request()
        payload = await _json_body(request)
        if isinstance(payload, JSONResponse):
            return payload
        try:
            await run_in_threadpool(service.check_visible, identifier)
        except InternshipNotFound:
            return not_found()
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
            return not_found()
        except ApplyConflict as error:
            code, message = _APPLY_ERRORS[error.reason]
            return error_response(409, code, message)
        response.headers.update(NO_STORE)
        return result

    @router.get(
        _OWN_APPLICATIONS,
        operation_id="listOwnApplications",
        response_model=list[StudentApplicationRepresentation],
        responses={code: {"model": AuthErrorResponse} for code in (401, 403, 422, 500)},
        openapi_extra={"parameters": [{
            "name": "internship_id", "in": "query", "required": False,
            "schema": {"type": "integer", "minimum": 1, "maximum": 2**63 - 1},
        }]},
    )
    async def list_own_applications(request: Request, response: Response):
        internship_id = None
        query = request.query_params.multi_items()
        if query:
            if len(query) != 1 or query[0][0] != "internship_id":
                return _invalid_request()
            internship_id = positive_id(query[0][1])
            if internship_id is None:
                return _invalid_request()
        if await _has_body(request):
            return _invalid_request()
        result = await run_in_threadpool(service.list_own, bearer_digest(request), internship_id)
        response.headers.update(NO_STORE)
        return result

    @router.get(
        _OWN_APPLICATION,
        operation_id="getOwnApplication",
        response_model=StudentApplicationDetails,
        responses={code: {"model": AuthErrorResponse} for code in (401, 403, 404, 409, 422, 500)},
        openapi_extra={"parameters": [{
            "name": "view", "in": "query", "required": False,
            "schema": {"type": "string", "enum": ["details", "resume"], "default": "details"},
        }]},
    )
    async def resume_application(
        reference: str, request: Request, response: Response,
        student: Annotated[AuthContext, Depends(authorize_student)],
    ):
        if not _valid_reference(reference):
            return _invalid_request()
        try:
            await run_in_threadpool(service.check_owned, student.account_id, reference)
            query = request.query_params.multi_items()
            if query not in ([], [("view", "details")], [("view", "resume")]) or await _has_body(request):
                return _invalid_request()
            result = await run_in_threadpool(
                service.details, bearer_digest(request), reference, resume=query == [("view", "resume")]
            )
        except ApplicationNotFound:
            return not_found()
        except ApplicationStateConflict:
            return error_response(409, "STATE_CONFLICT", "Дія недоступна")
        response.headers.update(NO_STORE)
        return result

    @router.post(
        _OWN_APPLICATION + "/save-draft",
        operation_id="saveExistingDraft",
        response_model=StudentApplicationRepresentation,
        responses={code: {"model": AuthErrorResponse} for code in (401, 403, 404, 409, 422, 500)},
    )
    async def save_existing_draft(
        reference: str, request: Request, response: Response,
        student: Annotated[AuthContext, Depends(authorize_student)],
    ):
        if not _valid_reference(reference):
            return _invalid_request()
        try:
            await run_in_threadpool(service.check_owned, student.account_id, reference)
            if request.query_params or await _has_body(request):
                return _invalid_request()
            result = await run_in_threadpool(service.save_draft, bearer_digest(request), reference)
        except ApplicationNotFound:
            return not_found()
        except ApplicationStateConflict:
            return error_response(409, "STATE_CONFLICT", "Дія недоступна")
        response.headers.update(NO_STORE)
        return result

    @router.post(
        "/api/v1/students/me/applications/{reference}/status-commands",
        operation_id="commandOwnApplication",
        response_model=StudentApplicationRepresentation,
        responses={
            code: {"model": AuthErrorResponse} for code in (400, 401, 403, 404, 409, 413, 415, 422, 500)
        },
        openapi_extra=request_body(StudentApplicationStatusCommand),
    )
    async def command_student_application(
        reference: str, request: Request, response: Response,
        student: Annotated[AuthContext, Depends(authorize_student)],
    ):
        if not _valid_reference(reference):
            return _invalid_request()
        payload = await _json_body(request)
        if isinstance(payload, JSONResponse):
            return payload
        try:
            await run_in_threadpool(service.check_owned, student.account_id, reference)
        except ApplicationNotFound:
            return not_found()
        if request.query_params:
            return _invalid_request()
        try:
            command = StudentApplicationStatusCommand.model_validate(payload)
        except ValueError:
            return _invalid_request()
        try:
            digest = bearer_digest(request)
            if command.target_status == "Withdrawn":
                result = await run_in_threadpool(
                    service.withdraw, digest, reference, command.expected_status
                )
            else:
                result = await run_in_threadpool(
                    service.submit, digest, reference, command.expected_status, command.target_status
                )
        except ApplicationNotFound:
            return not_found()
        except ApplicationStateConflict as error:
            return error_response(
                409, "STALE_STATE" if error.stale else "STATE_CONFLICT", "Дія недоступна"
            )
        except ApplyConflict as error:
            code, message = _APPLY_ERRORS[error.reason]
            return error_response(409, code, message)
        response.headers.update(NO_STORE)
        return result

    company_router = APIRouter(
        route_class=AuthRoute,
        dependencies=[
            Depends(HTTPBearer(auto_error=False)),
            Depends(require_roles(auth, "Company Representative")),
        ],
    )

    @company_router.get(
        _COMPANY_CANDIDATES,
        operation_id="listCandidates",
        response_model=CandidatesResponse,
        responses={code: {"model": AuthErrorResponse} for code in (401, 403, 404, 422, 500)},
        openapi_extra={"parameters": [{
            "name": "internship_id", "in": "path", "required": True,
            "schema": {"type": "integer", "minimum": 1, "maximum": 2**63 - 1},
        }]},
    )
    async def list_candidates(request: Request, response: Response):
        internship_id = request.path_params["internship_id"]
        identifier = positive_id(internship_id)
        if identifier is None or internship_id != str(identifier):
            return _invalid_request()
        try:
            result = await run_in_threadpool(
                service.list_candidates, bearer_digest(request), identifier,
                unexpected_input=bool(request.query_params) or await _has_body(request),
            )
        except InternshipNotFound:
            return not_found()
        except CandidateInputInvalid:
            return _invalid_request()
        response.headers.update(NO_STORE)
        return result

    @company_router.post(
        _COMPANY_CANDIDATES + "/{reference}/status-commands",
        operation_id="commandCandidate",
        response_model=CandidateRepresentation,
        responses={
            code: {"model": AuthErrorResponse} for code in (400, 401, 403, 404, 409, 413, 415, 422, 500)
        },
        openapi_extra=request_body(CompanyApplicationStatusCommand) | {"parameters": [
            {"name": "internship_id", "in": "path", "required": True,
             "schema": {"type": "integer", "minimum": 1, "maximum": 2**63 - 1}},
            {"name": "reference", "in": "path", "required": True,
             "schema": {"type": "string", "pattern": _REFERENCE, "minLength": 10, "maxLength": 23}},
        ]},
    )
    async def command_candidate(request: Request, response: Response):
        internship_id = request.path_params["internship_id"]
        reference = request.path_params["reference"]
        identifier = positive_id(internship_id)
        if identifier is None or internship_id != str(identifier) or not _valid_reference(reference):
            return _invalid_request()
        payload = await _json_body(request)
        if isinstance(payload, JSONResponse):
            return payload
        digest = bearer_digest(request)
        try:
            await run_in_threadpool(service.check_candidate, digest, identifier, reference)
            if request.query_params:
                return _invalid_request()
            try:
                command = CompanyApplicationStatusCommand.model_validate(payload)
            except ValueError:
                return _invalid_request()
            result = await run_in_threadpool(
                service.command_candidate, digest, identifier, reference,
                command.expected_status, command.target_status,
            )
        except (InternshipNotFound, ApplicationNotFound):
            return not_found()
        except ApplicationStateConflict as error:
            return error_response(
                409, "STALE_STATE" if error.stale else "STATE_CONFLICT", "Дія недоступна"
            )
        response.headers.update(NO_STORE)
        return result

    application_routes = APIRouter()
    application_routes.include_router(router)
    application_routes.include_router(company_router)
    return application_routes
