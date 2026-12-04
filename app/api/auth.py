"""Public signup request validation and API-02 response projection."""

import json
import sqlite3
from email.message import Message
from typing import Annotated, Literal

from argon2.exceptions import HashingError
from email_validator import EmailNotValidError, validate_email
from fastapi import APIRouter, Request, Response
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field, TypeAdapter, field_validator

from app.services.auth import (
    ClockUnsafe,
    CommitOutcomeUnknown,
    EmailConflict,
    SignupService,
)

_NO_STORE = {"Cache-Control": "no-store"}
_BODY_LIMIT = 256 * 1024


class SignupFields(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    email: str
    password: Annotated[str, Field(min_length=15, max_length=128, repr=False)]

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        normalized = value.strip().lower()
        if not 1 <= len(normalized) <= 254:
            raise ValueError("Invalid email length")
        try:
            normalized.encode("utf-8")
            validate_email(normalized, check_deliverability=False)
        except (EmailNotValidError, UnicodeError) as error:
            raise ValueError("Invalid email") from error
        return normalized

    @field_validator("password")
    @classmethod
    def validate_password_encoding(cls, value: str) -> str:
        value.encode("utf-8")
        return value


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


class SignupErrorResponse(BaseModel):
    code: str
    message: str


def _error(status: int, code: str, message: str) -> JSONResponse:
    body = SignupErrorResponse(code=code, message=message)
    return JSONResponse(body.model_dump(), status_code=status, headers=_NO_STORE)


def _unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key")
        result[key] = value
    return result


def _reject_json_constant(_: str) -> None:
    raise ValueError("Invalid JSON constant")


def signup_router(service: SignupService) -> APIRouter:
    router = APIRouter(prefix="/api/v1/auth")

    @router.post(
        "/signup",
        operation_id="signup",
        status_code=201,
        response_model=AuthResponse,
        responses={code: {"model": SignupErrorResponse} for code in (400, 409, 413, 415, 422, 500)},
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
        body = bytearray()
        async for chunk in request.stream():
            if len(body) + len(chunk) > _BODY_LIMIT:
                return _error(413, "PAYLOAD_TOO_LARGE", "Запит завеликий")
            body.extend(chunk)
        if body:
            content_type = Message()
            content_type["Content-Type"] = request.headers.get("content-type", "")
            if (
                content_type.get_content_type() != "application/json"
                or content_type.get_content_charset("utf-8") != "utf-8"
            ):
                return _error(415, "UNSUPPORTED_MEDIA_TYPE", "Непідтримуваний формат даних")
        try:
            payload = (
                json.loads(
                    body.decode("utf-8"),
                    object_pairs_hook=_unique_object,
                    parse_constant=_reject_json_constant,
                )
                if body else None
            )
        except (ValueError, RecursionError):
            return _error(400, "MALFORMED_JSON", "Некоректний формат JSON")
        try:
            if request.query_params:
                raise ValueError("Signup takes no query parameters")
            command = _SIGNUP_REQUEST.validate_python(payload)
        except ValueError:
            return _error(422, "VALIDATION_ERROR", "Некоректні вхідні дані")
        company_name = command.company_name if isinstance(command, CompanySignupRequest) else None
        try:
            result = await run_in_threadpool(
                service.signup, command.email, command.password, command.role, company_name
            )
        except EmailConflict:
            return _error(409, "EMAIL_CONFLICT", "Не вдалося зареєструватися")
        except ClockUnsafe:
            return _error(500, "CLOCK_UNSAFE", "Тимчасово неможливо безпечно виконати операцію")
        except CommitOutcomeUnknown:
            return _error(
                500, "COMMIT_OUTCOME_UNKNOWN",
                "Не вдалося підтвердити результат операції. Перевірте актуальний стан перед повторенням.",
            )
        except (sqlite3.Error, HashingError, OSError, RuntimeError):
            return _error(500, "INTERNAL_ERROR", "Внутрішня помилка системи")
        response.headers.update(_NO_STORE)
        return AuthResponse(token=result.token, expires_at=result.expires_at, role=result.role)

    return router
