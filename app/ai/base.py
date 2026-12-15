"""Bound untrusted text before handing it to a strict schema."""

from pydantic import ValidationError

from app.ai.schemas import Suggestion

MAX_RAW_BYTES = 4096


class InvalidOutput(Exception):
    """The provider returned an unusable payload."""


def checked_bytes(raw: object) -> bytes:
    if not isinstance(raw, str) or len(raw) > MAX_RAW_BYTES:
        raise InvalidOutput
    try:
        payload = raw.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise InvalidOutput from exc
    if len(payload) > MAX_RAW_BYTES:
        raise InvalidOutput
    return payload


def parse_suggestion(raw: object) -> Suggestion:
    payload = checked_bytes(raw)
    try:
        return Suggestion.model_validate_json(payload)
    except ValidationError as exc:
        raise InvalidOutput from exc
