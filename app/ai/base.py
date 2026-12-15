"""Bound untrusted text before handing it to a strict schema."""

from collections.abc import Callable
from dataclasses import dataclass, field
from time import perf_counter

from pydantic import ValidationError

from app.ai.adapter import TextProvider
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


def validate_raw[T](raw: object, parser: Callable[[bytes], T]) -> T:
    payload = checked_bytes(raw)
    try:
        return parser(payload)
    except ValidationError as exc:
        raise InvalidOutput from exc


def parse_suggestion(raw: object) -> Suggestion:
    return validate_raw(raw, Suggestion.model_validate_json)


@dataclass
class Attempt:
    card_ids: list[str]
    raw_valid: bool = False
    latency_ms: float = 0.0


@dataclass
class Execution:
    """Local to one request. Keep input and prompts out of exported telemetry."""

    title: str = field(repr=False)
    description: str = field(repr=False)
    provider: TextProvider = field(repr=False)
    budget: int
    actions: list[str] = field(default_factory=list)
    attempts: list[Attempt] = field(default_factory=list)

    def ask[T](self, prompt: str, cards: list[str], parse: Callable[[object], T]) -> T:
        if len(self.attempts) >= self.budget:
            raise RuntimeError("Provider budget exhausted")
        attempt = Attempt(cards.copy())
        self.attempts.append(attempt)
        start = perf_counter()
        try:
            result = parse(self.provider.generate(prompt))
            attempt.raw_valid = True
            return result
        finally:
            attempt.latency_ms = (perf_counter() - start) * 1000
