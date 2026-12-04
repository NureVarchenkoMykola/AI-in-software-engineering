"""Safe HTTP error projection for authentication routes."""

import sqlite3
from collections.abc import Awaitable, Callable

from argon2.exceptions import HashingError, VerificationError
from fastapi import Request, Response
from fastapi.responses import JSONResponse
from fastapi.routing import APIRoute
from pydantic import BaseModel

from app.services.auth import (
    AuthRequired,
    ClockUnsafe,
    CommitOutcomeUnknown,
    EmailConflict,
    InvalidCredentials,
    RoleForbidden,
)

NO_STORE = {"Cache-Control": "no-store"}


class AuthErrorResponse(BaseModel):
    code: str
    message: str


def error_response(status: int, code: str, message: str) -> JSONResponse:
    headers = dict(NO_STORE)
    if code == "AUTH_REQUIRED":
        headers["WWW-Authenticate"] = "Bearer"
    return JSONResponse(
        AuthErrorResponse(code=code, message=message).model_dump(),
        status_code=status,
        headers=headers,
    )


class AuthRoute(APIRoute):
    def get_route_handler(self) -> Callable[[Request], Awaitable[Response]]:
        handler = super().get_route_handler()

        async def route(request: Request) -> Response:
            try:
                return await handler(request)
            except AuthRequired:
                return error_response(401, "AUTH_REQUIRED", "Потрібна автентифікація")
            except InvalidCredentials:
                return error_response(401, "INVALID_CREDENTIALS", "Не вдалося увійти")
            except RoleForbidden:
                return error_response(403, "ROLE_FORBIDDEN", "Дія недоступна")
            except EmailConflict:
                return error_response(409, "EMAIL_CONFLICT", "Не вдалося зареєструватися")
            except ClockUnsafe:
                return error_response(
                    500, "CLOCK_UNSAFE", "Тимчасово неможливо безпечно виконати операцію"
                )
            except CommitOutcomeUnknown:
                return error_response(
                    500, "COMMIT_OUTCOME_UNKNOWN",
                    "Не вдалося підтвердити результат операції. Перевірте актуальний стан перед повторенням.",
                )
            except (sqlite3.Error, HashingError, VerificationError, OSError, RuntimeError):
                return error_response(500, "INTERNAL_ERROR", "Внутрішня помилка системи")

        return route
