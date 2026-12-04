"""Student-only profile routes and their public schemas."""

import re
from pathlib import Path

from email_validator import EmailNotValidError, validate_email
from fastapi import APIRouter, Depends, Request, Response
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse
from fastapi.security import HTTPBearer
from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.api.auth import _invalid_request, _json_body
from app.api.dependencies import bearer_digest, require_roles
from app.api.errors import NO_STORE, AuthErrorResponse, AuthRoute, error_response
from app.services.auth import SignupService
from app.services.profile import ProfileIncomplete, ProfileService


class StudentProfileResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True, extra="forbid")

    full_name: str | None
    academic_group: str | None
    contact_email: str | None
    phone_number: str | None
    skills: list[str]
    interests: list[str]


class StudentProfilePatch(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", json_schema_extra={"minProperties": 1})

    # Defaults permit omission. Explicit input is still validated against each type.
    full_name: str = Field(default=None)
    academic_group: str = Field(default=None)
    contact_email: str | None = None
    phone_number: str | None = None
    skills: list[str] = Field(default=None, max_length=50)
    interests: list[str] = Field(default=None, max_length=50)

    @field_validator("full_name", "academic_group")
    @classmethod
    def check_required_text(cls, value: str, info) -> str:
        value = value.strip()
        limit = 150 if info.field_name == "full_name" else 50
        if not 1 <= len(value) <= limit:
            raise ValueError("Invalid text length")
        value.encode("utf-8")
        return value

    @field_validator("contact_email")
    @classmethod
    def check_email(cls, value: str | None) -> str | None:
        value = value.strip() if value is not None else ""
        if not value:
            return None
        if len(value) > 254:
            raise ValueError("Invalid email length")
        try:
            value.encode("utf-8")
            validate_email(value, check_deliverability=False)
        except EmailNotValidError as error:
            raise ValueError("Invalid email") from error
        return value

    @field_validator("phone_number")
    @classmethod
    def check_phone(cls, value: str | None) -> str | None:
        value = value.strip() if value is not None else ""
        if not value:
            return None
        if len(value) > 32 or not re.fullmatch(r"\+?[0-9 ()-]+", value):
            raise ValueError("Invalid phone format")
        if not 7 <= sum(character.isdigit() for character in value) <= 15:
            raise ValueError("Invalid digit count")
        return value

    @field_validator("skills", "interests")
    @classmethod
    def check_list(cls, values: list[str]) -> list[str]:
        unique: dict[str, str] = {}
        for value in values:
            item = value.strip()
            if not 1 <= len(item) <= 100:
                raise ValueError("Invalid list item length")
            item.encode("utf-8")
            unique.setdefault(item.casefold(), item)
        return list(unique.values())


def profile_router(path: Path, auth: SignupService) -> APIRouter:
    service = ProfileService(path, auth)
    router = APIRouter(
        prefix="/api/v1/students/me",
        route_class=AuthRoute,
        dependencies=[Depends(HTTPBearer(auto_error=False)), Depends(require_roles(auth, "Student"))],
        responses={code: {"model": AuthErrorResponse} for code in (401, 403, 422, 500)},
    )

    @router.get("/profile", operation_id="getOwnProfile", response_model=StudentProfileResponse)
    async def get_profile(request: Request, response: Response) -> StudentProfileResponse | JSONResponse:
        if request.query_params:
            return _invalid_request()
        async for chunk in request.stream():
            if chunk:
                return _invalid_request()
        result = await run_in_threadpool(service.get, bearer_digest(request))
        response.headers.update(NO_STORE)
        return StudentProfileResponse.model_validate(result)

    @router.patch(
        "/profile",
        operation_id="patchOwnProfile",
        response_model=StudentProfileResponse,
        responses={code: {"model": AuthErrorResponse} for code in (400, 413, 415)},
        openapi_extra={"requestBody": {"required": True, "content": {
            "application/json": {"schema": StudentProfilePatch.model_json_schema()}
        }}},
    )
    async def patch_profile(
        request: Request, response: Response
    ) -> StudentProfileResponse | JSONResponse:
        payload = await _json_body(request)
        if isinstance(payload, JSONResponse):
            return payload
        if request.query_params:
            return _invalid_request()
        try:
            command = StudentProfilePatch.model_validate(payload)
        except ValueError:
            return _invalid_request()
        if not command.model_fields_set:
            return _invalid_request()
        try:
            result = await run_in_threadpool(
                service.patch, bearer_digest(request), command.model_dump(exclude_unset=True)
            )
        except ProfileIncomplete:
            return error_response(422, "PROFILE_INCOMPLETE", "Заповніть обов’язкові поля профілю")
        response.headers.update(NO_STORE)
        return StudentProfileResponse.model_validate(result)

    return router
