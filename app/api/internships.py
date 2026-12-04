"""Company internship management routes and their public schemas."""

import re
from datetime import date
from pathlib import Path
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Request, Response
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse
from fastapi.security import HTTPBearer
from pydantic import BaseModel, ConfigDict, Field, ValidationInfo, field_validator

from app.api.auth import _invalid_request, _json_body
from app.api.dependencies import bearer_digest, require_roles
from app.api.errors import NO_STORE, AuthErrorResponse, AuthRoute, error_response
from app.data.internships import InternshipFields
from app.services.auth import SignupService
from app.services.internships import (
    InternshipNotFound,
    InternshipService,
    InternshipStateConflict,
)

_MAX_ID = 2**63 - 1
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


class CompanyInternshipRepresentation(InternshipCreate):
    internship_id: int
    company_id: int
    company_name: str
    status: Literal["Draft", "Pending Review", "Published", "Rejected", "Closed"]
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
    allowed_actions: list[Literal["edit", "send_for_review", "close", "applications"]]
    last_rejection_comment: str | None = None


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
    return {"requestBody": {"required": True, "content": {
        "application/json": {"schema": model.model_json_schema()}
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

    return router
