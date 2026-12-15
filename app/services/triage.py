"""Request-local base triage. No persistence or knowledge of HTTP."""

import re
from collections.abc import Callable
from dataclasses import dataclass
from typing import Literal

from app.ai.adapter import ProviderUnavailable, TextProvider
from app.ai.base import InvalidOutput, parse_suggestion
from app.ai.cards import CardCatalog
from app.ai.prompts import base_prompt
from app.ai.rules import RuleBasedClassifier
from app.ai.schemas import Suggestion

type Failure = Literal["disabled", "invalid_output", "timeout", "unavailable"]
type ProviderFactory = Callable[[], TextProvider]

_CONTACT = re.compile(
    r"(?<![\w.+-])[\w.+-]+@[\w.-]+\.\w+|(?<!\d)\+?(?:\d[ ().-]*){8,14}\d(?!\d)"
)


@dataclass(frozen=True)
class TriageRun:
    suggestion: Suggestion
    selected_card_ids: list[str]
    retrieved_card_ids: list[str]
    provider_calls: int
    error_code: Failure | None

    @property
    def raw_valid(self) -> bool | None:
        return self.error_code is None if self.provider_calls else None


class TriageService:
    def __init__(self, catalog: CardCatalog, factory: ProviderFactory | None) -> None:
        self._catalog = catalog
        self._factory = factory
        self._rules = RuleBasedClassifier()

    def run(self, title: str | None, description: str | None) -> TriageRun:
        title = _CONTACT.sub("[контакт]", title or "")
        description = _CONTACT.sub("[контакт]", description or "")
        cards = self._catalog.select(title, description)
        selected = [card.id for card in cards]
        retrieved = []
        calls = 0
        error: Failure = "disabled"
        if self._factory is not None:
            provider = self._factory()
            prompt = base_prompt(title, description, cards)
            calls += 1
            retrieved = selected.copy()
            try:
                raw = provider.generate(prompt)
            except TimeoutError:
                error = "timeout"
            except ProviderUnavailable:
                error = "unavailable"
            else:
                try:
                    suggestion = parse_suggestion(raw)
                except InvalidOutput:
                    error = "invalid_output"
                else:
                    return TriageRun(suggestion, selected, retrieved, calls, None)

        return TriageRun(
            self._rules.classify(title, description), selected, retrieved, calls, error
        )
