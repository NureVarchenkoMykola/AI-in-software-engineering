"""Company internship management and moderator review routes."""

import re
from datetime import date
from pathlib import Path
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Request, Response
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse
from fastapi.security import HTTPBearer
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    TypeAdapter,
    ValidationInfo,
    field_validator,
)

from app.api.auth import _invalid_request, _json_body
from app.api.dependencies import bearer_digest, require_roles
from app.api.errors import NO_STORE, AuthErrorResponse, AuthRoute, error_response
from app.data.internships import InternshipFields
from app.domain import ApplyBlockReason, CatalogueFilters
from app.services.auth import AuthContext, RoleForbidden, SignupService
from app.services.internships import (
    CompanyCommandConflict,
    InternshipNotFound,
    InternshipService,
    InternshipStateConflict,
    StaleReview,
)

_MAX_ID = 2**63 - 1
_STUDENT_FILTERS = frozenset({"q", "company_id", "direction", "technology", "work_format"})
_CATALOGUE_PARAMETERS = [
    {"name": name, "in": "query", "required": False, "schema": schema}
    for name, schema in (
        ("q", {"type": "string", "maxLength": 2000}),
        ("company_id", {"type": "integer", "minimum": 1, "maximum": _MAX_ID}),
        ("direction", {"type": "string", "maxLength": 150}),
        ("technology", {"type": "string", "maxLength": 100}),
        ("work_format", {"type": "string", "enum": ["Remote", "Office"]}),
    )
]
_TEXT_LIMITS = {
    "title": 150, "direction": 150, "description": 5000, "responsibilities": 5000,
    "requirements": 5000, "location": 200, "duration": 100, "mentor_contact": 200,
}


class InternshipCreate(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    title: str | None = None
    direction: str | None = None
    technology_stack: list[str] = Field(default_factory=list, max_length=50)
    description: str | None = None
    responsibilities: str | None = None
    requirements: str | None = None
    places: Annotated[int, Field(gt=0, le=_MAX_ID)] | None = None
    location: str | None = None
    work_format: Literal["Remote", "Office"] | None = None
    duration: str | None = None
    mentor_contact: str | None = None
    deadline: str | None = None

    @field_validator(*_TEXT_LIMITS)
    @classmethod
    def normalize_text(cls, value: str | None, info: ValidationInfo) -> str | None:
        if value is None:
            return None
        value = value.strip()
        if len(value) > _TEXT_LIMITS[info.field_name]:
            raise ValueError("Text is too long")
        value.encode("utf-8")
        return value or None

    @field_validator("technology_stack")
    @classmethod
    def normalize_stack(cls, values: list[str]) -> list[str]:
        unique: dict[str, str] = {}
        for value in values:
            item = value.strip()
            if not 1 <= len(item) <= 100:
                raise ValueError("Invalid technology name length")
            item.encode("utf-8")
            unique.setdefault(item.casefold(), item)
        return list(unique.values())

    @field_validator("deadline")
    @classmethod
    def validate_deadline(cls, value: str | None) -> str | None:
        if value is not None:
            if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
                raise ValueError("Expected YYYY-MM-DD")
            date.fromisoformat(value)
        return value


class InternshipPatch(InternshipCreate):
    model_config = ConfigDict(json_schema_extra={"minProperties": 1})


class _InternshipRepresentationFields(InternshipCreate):
    internship_id: int
    company_name: str
    title: str | None = Field()
    direction: str | None = Field()
    technology_stack: list[str] = Field(max_length=50)
    description: str | None = Field()
    responsibilities: str | None = Field()
    requirements: str | None = Field()
    places: Annotated[int, Field(gt=0, le=_MAX_ID)] | None = Field()
    location: str | None = Field()
    work_format: Literal["Remote", "Office"] | None = Field()
    duration: str | None = Field()
    mentor_contact: str | None = Field()
    deadline: str | None = Field()


_InternshipStatus = Literal["Draft", "Pending Review", "Published", "Rejected", "Closed"]


class CompanyInternshipRepresentation(_InternshipRepresentationFields):
    company_id: int
    status: _InternshipStatus
    allowed_actions: list[Literal["edit", "send_for_review", "close", "applications"]]
    last_rejection_comment: str | None = None


class ModeratorReviewRepresentation(_InternshipRepresentationFields):
    status: Literal["Pending Review"]
    review_revision: Annotated[int, Field(ge=1, le=_MAX_ID)]


class _PublicInternshipFields(BaseModel):
    model_config = ConfigDict(extra="forbid")

    internship_id: Annotated[int, Field(gt=0, le=_MAX_ID)]
    company_id: Annotated[int, Field(gt=0, le=_MAX_ID)]
    company_name: str
    title: str | None
    technology_stack: list[str]
    location: str | None
    work_format: Literal["Remote", "Office"] | None
    deadline: str | None
    deadline_expired: bool


class InternshipCard(_PublicInternshipFields):
    status: Literal["Published"]


class InternshipDetails(_PublicInternshipFields):
    status: Literal["Published", "Closed"]
    direction: str | None
    description: str | None
    responsibilities: str | None
    requirements: str | None
    places: int | None
    duration: str | None
    mentor_contact: str | None


class StudentInternshipDetails(InternshipDetails):
    can_apply: bool
    apply_block_reason: ApplyBlockReason | None


class CompanyInternshipCommand(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    action: Literal["send_for_review", "close"]
    expected_status: _InternshipStatus


class _ReviewCommand(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    review_revision: Annotated[int, Field(ge=1, le=_MAX_ID)]


class ApproveCommand(_ReviewCommand):
    action: Literal["approve"]


class RejectCommand(_ReviewCommand):
    action: Literal["reject"]
    comment: str | None = None

    @field_validator("comment")
    @classmethod
    def normalize_comment(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        if len(value) > 500:
            raise ValueError("Comment is too long")
        value.encode("utf-8")
        return value or None


_MODERATION_COMMAND = TypeAdapter(Annotated[ApproveCommand | RejectCommand, Field(discriminator="action")])


class ModerationResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    internship_id: int
    action: Literal["approve", "reject"]
    resulting_status: Literal["Published", "Rejected"]


class _FieldError(BaseModel):
    field: str
    message: str


class _CompanyCommandError(AuthErrorResponse):
    field_errors: list[_FieldError] | None = None


def _company_conflict(error: CompanyCommandConflict) -> JSONResponse:
    if error.code == "INCOMPLETE_DRAFT":
        body = _CompanyCommandError(
            code=error.code,
            message="Заповніть та перевірте обов’язкові поля",
            field_errors=[_FieldError(field=name, message="Обов’язкове поле") for name in error.missing],
        )
        return JSONResponse(body.model_dump(), status_code=409, headers=NO_STORE)
    if error.code == "NO_CORRECTIONS":
        return error_response(409, error.code, "Спочатку збережіть виправлення")
    return error_response(409, error.code, "Дія недоступна")


def _not_found() -> JSONResponse:
    return error_response(404, "NOT_FOUND", "Ресурс не знайдено")


def _positive_id(value: str) -> int | None:
    if not re.fullmatch(r"[0-9]{1,19}", value):
        return None
    result = int(value)
    return result if 0 < result <= _MAX_ID else None


async def _unexpected_input(request: Request) -> bool:
    if request.query_params:
        return True
    async for chunk in request.stream():
        if chunk:
            return True
    return False


def _request_body(model: type[BaseModel]) -> dict[str, object]:
    return _request_body_schema(model.model_json_schema())


def _request_body_schema(schema: dict[str, object]) -> dict[str, object]:
    return {"requestBody": {"required": True, "content": {
        "application/json": {"schema": schema}
    }}}


def internship_router(path: Path, auth: SignupService) -> APIRouter:
    service = InternshipService(path, auth)
    router = APIRouter(
        prefix="/api/v1/companies/me/internships",
        route_class=AuthRoute,
        dependencies=[
            Depends(HTTPBearer(auto_error=False)),
            Depends(require_roles(auth, "Company Representative")),
        ],
        responses={code: {"model": AuthErrorResponse} for code in (401, 403, 422, 500)},
    )

    @router.get(
        "", operation_id="listCompanyInternships",
        response_model=list[CompanyInternshipRepresentation], response_model_exclude_unset=True,
    )
    async def list_internships(request: Request, response: Response):
        if await _unexpected_input(request):
            return _invalid_request()
        response.headers.update(NO_STORE)
        return await run_in_threadpool(service.list, bearer_digest(request))

    @router.post(
        "", operation_id="createInternship", status_code=201,
        response_model=CompanyInternshipRepresentation, response_model_exclude_unset=True,
        responses={code: {"model": AuthErrorResponse} for code in (400, 413, 415)},
        openapi_extra=_request_body(InternshipCreate),
    )
    async def create_internship(request: Request, response: Response):
        payload = await _json_body(request)
        if isinstance(payload, JSONResponse):
            return payload
        if request.query_params:
            return _invalid_request()
        try:
            command = InternshipCreate.model_validate(payload)
        except ValueError:
            return _invalid_request()
        response.headers.update(NO_STORE)
        return await run_in_threadpool(
            service.create, bearer_digest(request), InternshipFields(**command.model_dump())
        )

    @router.get(
        "/{internship_id}", operation_id="getCompanyInternship",
        response_model=CompanyInternshipRepresentation, response_model_exclude_unset=True,
        responses={404: {"model": AuthErrorResponse}},
    )
    async def get_internship(internship_id: str, request: Request, response: Response):
        identifier = _positive_id(internship_id)
        if identifier is None:
            return _invalid_request()
        try:
            result = await run_in_threadpool(service.get, bearer_digest(request), identifier)
        except InternshipNotFound:
            return _not_found()
        if await _unexpected_input(request):
            return _invalid_request()
        response.headers.update(NO_STORE)
        return result

    @router.patch(
        "/{internship_id}", operation_id="patchCompanyInternship",
        response_model=CompanyInternshipRepresentation, response_model_exclude_unset=True,
        responses={code: {"model": AuthErrorResponse} for code in (400, 404, 409, 413, 415)},
        openapi_extra=_request_body(InternshipPatch),
    )
    async def patch_internship(internship_id: str, request: Request, response: Response):
        identifier = _positive_id(internship_id)
        if identifier is None:
            return _invalid_request()
        digest = bearer_digest(request)
        try:
            await run_in_threadpool(service.get, digest, identifier)
        except InternshipNotFound:
            return _not_found()
        payload = await _json_body(request)
        if isinstance(payload, JSONResponse):
            return payload
        if request.query_params:
            return _invalid_request()
        try:
            command = InternshipPatch.model_validate(payload)
        except ValueError:
            return _invalid_request()
        if not command.model_fields_set:
            return _invalid_request()
        try:
            result = await run_in_threadpool(
                service.patch, digest, identifier, command.model_dump(exclude_unset=True)
            )
        except InternshipNotFound:
            return _not_found()
        except InternshipStateConflict:
            return error_response(409, "STATE_CONFLICT", "Дія недоступна")
        response.headers.update(NO_STORE)
        return result

    @router.post(
        "/{internship_id}/commands", operation_id="commandCompanyInternship",
        response_model=CompanyInternshipRepresentation, response_model_exclude_unset=True,
        responses={
            **{code: {"model": AuthErrorResponse} for code in (400, 404, 413, 415)},
            409: {"model": _CompanyCommandError},
        },
        openapi_extra=_request_body(CompanyInternshipCommand),
    )
    async def command_internship(internship_id: str, request: Request, response: Response):
        identifier = _positive_id(internship_id)
        if identifier is None:
            return _invalid_request()
        digest = bearer_digest(request)
        try:
            await run_in_threadpool(service.get, digest, identifier)
        except InternshipNotFound:
            return _not_found()
        payload = await _json_body(request)
        if isinstance(payload, JSONResponse):
            return payload
        if request.query_params:
            return _invalid_request()
        try:
            command = CompanyInternshipCommand.model_validate(payload)
        except ValueError:
            return _invalid_request()
        try:
            result = await run_in_threadpool(
                service.company_command, digest, identifier, command.action, command.expected_status
            )
        except InternshipNotFound:
            return _not_found()
        except CompanyCommandConflict as error:
            return _company_conflict(error)
        response.headers.update(NO_STORE)
        return result

    combined = APIRouter()
    combined.include_router(router)
    combined.include_router(_moderation_router(service, auth))
    combined.include_router(_catalogue_router(service, auth))
    return combined


def _catalogue_router(service: InternshipService, auth: SignupService) -> APIRouter:
    authorize = require_roles(auth)
    router = APIRouter(
        prefix="/api/v1/internships",
        route_class=AuthRoute,
        dependencies=[Depends(HTTPBearer(auto_error=False))],
        responses={code: {"model": AuthErrorResponse} for code in (401, 403, 422, 500)},
    )

    @router.get(
        "", operation_id="listCatalogue", response_model=list[InternshipCard],
        openapi_extra={"parameters": _CATALOGUE_PARAMETERS},
    )
    async def list_catalogue(
        request: Request, response: Response, context: Annotated[AuthContext, Depends(authorize)]
    ):
        if context.role != "Student" and _STUDENT_FILTERS.intersection(request.query_params):
            raise RoleForbidden
        try:
            filters = _catalogue_filters(request)
        except ValueError:
            return _invalid_request()
        async for chunk in request.stream():
            if chunk:
                return _invalid_request()
        response.headers.update(NO_STORE)
        return await run_in_threadpool(service.catalogue, bearer_digest(request), filters)

    @router.get(
        "/{internship_id}", operation_id="getInternshipDetails",
        response_model=StudentInternshipDetails | InternshipDetails,
        dependencies=[Depends(authorize)],
        responses={404: {"model": AuthErrorResponse}},
    )
    async def get_internship_details(internship_id: str, request: Request, response: Response):
        identifier = _positive_id(internship_id)
        if identifier is None:
            return _invalid_request()
        try:
            result = await run_in_threadpool(service.public_detail, bearer_digest(request), identifier)
        except InternshipNotFound:
            return _not_found()
        if await _unexpected_input(request):
            return _invalid_request()
        response.headers.update(NO_STORE)
        return result

    return router


def _catalogue_filters(request: Request) -> CatalogueFilters:
    params = request.query_params
    if set(params) - _STUDENT_FILTERS or len(params.multi_items()) != len(params):
        raise ValueError("Unknown or repeated filter")
    company = None
    if "company_id" in params:
        company = _positive_id(params["company_id"])
        if company is None:
            raise ValueError("Invalid company ID")
    work_format = params.get("work_format")
    if work_format is not None and work_format not in ("Remote", "Office"):
        raise ValueError("Invalid work format")
    q = params.get("q", "").strip()
    if len(q) > 2000:
        raise ValueError("Search text is too long")
    return CatalogueFilters(
        q=q.casefold(), company_id=company,
        direction=_exact_text_filter(params.get("direction"), 150),
        technology=_exact_text_filter(params.get("technology"), 100),
        work_format=work_format,
    )


def _exact_text_filter(value: str | None, limit: int) -> str | None:
    if value is None:
        return None
    value = value.strip()
    if not 1 <= len(value) <= limit:
        raise ValueError("Invalid text filter")
    return value.casefold()


def _moderation_router(service: InternshipService, auth: SignupService) -> APIRouter:
    router = APIRouter(
        prefix="/api/v1/moderation/internships",
        route_class=AuthRoute,
        dependencies=[Depends(HTTPBearer(auto_error=False)), Depends(require_roles(auth, "Moderator"))],
        responses={code: {"model": AuthErrorResponse} for code in (401, 403, 422, 500)},
    )

    @router.get(
        "", operation_id="listModerationQueue", response_model=list[ModeratorReviewRepresentation],
    )
    async def list_queue(request: Request, response: Response):
        if await _unexpected_input(request):
            return _invalid_request()
        response.headers.update(NO_STORE)
        return await run_in_threadpool(service.moderation_queue, bearer_digest(request))

    @router.get(
        "/{internship_id}", operation_id="getModerationInternship",
        response_model=ModeratorReviewRepresentation, responses={404: {"model": AuthErrorResponse}},
    )
    async def get_review(internship_id: str, request: Request, response: Response):
        identifier = _positive_id(internship_id)
        if identifier is None:
            return _invalid_request()
        try:
            result = await run_in_threadpool(service.moderation_detail, bearer_digest(request), identifier)
        except InternshipNotFound:
            return _not_found()
        if await _unexpected_input(request):
            return _invalid_request()
        response.headers.update(NO_STORE)
        return result

    @router.post(
        "/{internship_id}/commands", operation_id="moderateInternship", response_model=ModerationResult,
        responses={code: {"model": AuthErrorResponse} for code in (400, 404, 409, 413, 415)},
        openapi_extra=_request_body_schema({
            "oneOf": [ApproveCommand.model_json_schema(), RejectCommand.model_json_schema()],
        }),
    )
    async def moderate_internship(internship_id: str, request: Request, response: Response):
        identifier = _positive_id(internship_id)
        if identifier is None:
            return _invalid_request()
        payload = await _json_body(request)
        if isinstance(payload, JSONResponse):
            return payload
        if request.query_params:
            return _invalid_request()
        try:
            command = _MODERATION_COMMAND.validate_python(payload)
        except ValueError:
            return _invalid_request()
        comment = command.comment if isinstance(command, RejectCommand) else None
        try:
            result = await run_in_threadpool(
                service.moderate, bearer_digest(request), identifier,
                command.review_revision, command.action, comment,
            )
        except InternshipNotFound:
            return _not_found()
        except StaleReview:
            return error_response(409, "STALE_REVIEW", "Дія недоступна")
        response.headers.update(NO_STORE)
        return result

    return router
