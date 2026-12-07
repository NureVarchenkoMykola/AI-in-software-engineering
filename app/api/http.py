"""HTTP helpers shared by API routers."""

import re

from fastapi import Request, Response
from fastapi.exception_handlers import http_exception_handler
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from starlette.exceptions import HTTPException

from app.api.errors import error_response


async def handle_http_exception(request: Request, exc: HTTPException) -> Response:
    if exc.status_code != 405:
        return await http_exception_handler(request, exc)
    response = error_response(405, "METHOD_NOT_ALLOWED", "Метод недоступний")
    response.headers.update(exc.headers or {})
    return response


def not_found() -> JSONResponse:
    return error_response(404, "NOT_FOUND", "Ресурс не знайдено")


def positive_id(value: str) -> int | None:
    if not re.fullmatch(r"[0-9]{1,19}", value):
        return None
    result = int(value)
    return result if 0 < result <= 2**63 - 1 else None


def request_body(model: type[BaseModel]) -> dict[str, object]:
    return request_body_schema(model.model_json_schema())


def request_body_schema(schema: dict[str, object]) -> dict[str, object]:
    return {"requestBody": {"required": True, "content": {
        "application/json": {"schema": schema}
    }}}
