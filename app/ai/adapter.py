"""Local text-only port. No I/O or access to application state."""

from collections import deque
from typing import Protocol


class TextProvider(Protocol):
    def generate(self, prompt: str) -> str: ...


class ProviderUnavailable(Exception):
    """The configured provider could not serve the request."""


class MockLLM:
    def __init__(self, *responses: str | Exception) -> None:
        self._responses = deque(responses)
        self.prompts: list[str] = []

    def generate(self, prompt: str) -> str:
        self.prompts.append(prompt)
        if not self._responses:
            raise AssertionError("Unexpected provider call")
        result = self._responses.popleft()
        if isinstance(result, Exception):
            raise result
        return result


def demo_provider(*, agent: bool = False) -> MockLLM:
    """One fixed response per request, independent of input and benchmark labels."""
    raw = '{"category":"other","priority":"medium","summary":"Бракує опису проблеми та її наслідків."}'
    if agent:
        raw = '{"action":"finish","suggestion":' + raw + "}"
    return MockLLM(raw)
