"""HTTP helpers shared by API routers."""

import re

from fastapi.responses import JSONResponse
from pydantic import BaseModel

from app.api.errors import error_response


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
