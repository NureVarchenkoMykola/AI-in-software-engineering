"""HTTP routes for signup, login and logout."""

import json
from email.message import Message
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Request, Response
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse
from fastapi.security import HTTPBearer
from pydantic import BaseModel, ConfigDict, Field, TypeAdapter, field_validator

from app.api.dependencies import bearer_digest
from app.api.errors import NO_STORE, AuthErrorResponse, AuthRoute, error_response
from app.security import normalize_email
from app.services.auth import SignupService

_BODY_LIMIT = 256 * 1024


class LoginRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    email: str
    password: Annotated[str, Field(min_length=1, max_length=128, repr=False)]

    @field_validator("email")
    @classmethod
    def canonical_email(cls, value: str) -> str:
        return normalize_email(value)

    @field_validator("password")
    @classmethod
    def validate_password_encoding(cls, value: str) -> str:
        value.encode("utf-8")
        return value


class SignupFields(LoginRequest):
    password: Annotated[str, Field(min_length=15, max_length=128, repr=False)]


class StudentSignupRequest(SignupFields):
    role: Literal["Student"]


class CompanySignupRequest(SignupFields):
    role: Literal["Company Representative"]
    company_name: str

    @field_validator("company_name")
    @classmethod
    def normalize_company_name(cls, value: str) -> str:
        name = value.strip()
        if not 1 <= len(name) <= 200:
            raise ValueError("Invalid company name length")
        name.encode("utf-8")
        return name


_SIGNUP_REQUEST = TypeAdapter(
    Annotated[StudentSignupRequest | CompanySignupRequest, Field(discriminator="role")]
)


class AuthResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    token: str = Field(min_length=1, repr=False)
    expires_at: str = Field(
        min_length=1, pattern="Z$", json_schema_extra={"format": "date-time"}
    )
    role: Literal["Student", "Company Representative", "Moderator"]


def _unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key")
        result[key] = value
    return result


def _reject_json_constant(_: str) -> None:
    raise ValueError("Invalid JSON constant")


async def _json_body(request: Request) -> object:
    body = bytearray()
    async for chunk in request.stream():
        if len(body) + len(chunk) > _BODY_LIMIT:
            return error_response(413, "PAYLOAD_TOO_LARGE", "Запит завеликий")
        body.extend(chunk)
    if not body:
        return None
    content_type = Message()
    content_type["Content-Type"] = request.headers.get("content-type", "")
    if (
        content_type.get_content_type() != "application/json"
        or content_type.get_content_charset("utf-8") != "utf-8"
    ):
        return error_response(415, "UNSUPPORTED_MEDIA_TYPE", "Непідтримуваний формат даних")
    try:
        return json.loads(
            body.decode("utf-8"),
            object_pairs_hook=_unique_object,
            parse_constant=_reject_json_constant,
        )
    except (ValueError, RecursionError):
        return error_response(400, "MALFORMED_JSON", "Некоректний формат JSON")


def _invalid_request() -> JSONResponse:
    return error_response(422, "VALIDATION_ERROR", "Некоректні вхідні дані")


def signup_router(service: SignupService) -> APIRouter:
    router = APIRouter(prefix="/api/v1/auth", route_class=AuthRoute)

    @router.post(
        "/signup",
        operation_id="signup",
        status_code=201,
        response_model=AuthResponse,
        responses={code: {"model": AuthErrorResponse} for code in (400, 409, 413, 415, 422, 500)},
        openapi_extra={
            "requestBody": {
                "required": True,
                "content": {
                    "application/json": {
                        "schema": {
                            "oneOf": [
                                StudentSignupRequest.model_json_schema(),
                                CompanySignupRequest.model_json_schema(),
                            ],
                        }
                    }
                },
            }
        },
    )
    async def signup(request: Request, response: Response) -> AuthResponse | JSONResponse:
        payload = await _json_body(request)
        if isinstance(payload, JSONResponse):
            return payload
        try:
            if request.query_params:
                raise ValueError("Signup takes no query parameters")
            command = _SIGNUP_REQUEST.validate_python(payload)
        except ValueError:
            return _invalid_request()
        company_name = command.company_name if isinstance(command, CompanySignupRequest) else None
        result = await run_in_threadpool(
            service.signup, command.email, command.password, command.role, company_name
        )
        response.headers.update(NO_STORE)
        return AuthResponse(token=result.token, expires_at=result.expires_at, role=result.role)

    @router.post(
        "/login",
        operation_id="login",
        response_model=AuthResponse,
        responses={code: {"model": AuthErrorResponse} for code in (400, 401, 413, 415, 422, 500)},
        openapi_extra={
            "requestBody": {
                "required": True,
                "content": {"application/json": {"schema": LoginRequest.model_json_schema()}},
            }
        },
    )
    async def login(request: Request, response: Response) -> AuthResponse | JSONResponse:
        payload = await _json_body(request)
        if isinstance(payload, JSONResponse):
            return payload
        try:
            if request.query_params:
                return _invalid_request()
            command = LoginRequest.model_validate(payload)
        except ValueError:
            return _invalid_request()
        result = await run_in_threadpool(service.login, command.email, command.password)
        response.headers.update(NO_STORE)
        return AuthResponse(token=result.token, expires_at=result.expires_at, role=result.role)

    @router.post(
        "/logout",
        operation_id="logout",
        status_code=204,
        response_class=Response,
        dependencies=[Depends(HTTPBearer(auto_error=False))],
        responses={code: {"model": AuthErrorResponse} for code in (401, 403, 422, 500)},
    )
    async def logout(request: Request) -> Response:
        digest = bearer_digest(request)
        await run_in_threadpool(service.authenticate, digest)
        if request.query_params:
            return _invalid_request()
        async for chunk in request.stream():
            if chunk:
                return _invalid_request()
        await run_in_threadpool(service.logout, digest)
        return Response(status_code=204, headers=NO_STORE)

    return router
