"""Request-local triage. No persistence or knowledge of HTTP."""

import re
from collections.abc import Callable
from dataclasses import dataclass
from time import perf_counter
from typing import Literal

from app.ai.adapter import ProviderUnavailable, TextProvider
from app.ai.agent import run_agent
from app.ai.base import Attempt, Execution, InvalidOutput, parse_suggestion
from app.ai.cards import CardCatalog
from app.ai.prompts import AGENT_VERSION, BASE_VERSION, base_prompt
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
    attempts: list[Attempt]
    error_code: Failure | None
    algorithm: str
    provider: str
    prompt_version: str
    actions: list[str]
    latency_ms: float

    @property
    def retrieved_card_ids(self) -> list[str]:
        return [key for attempt in self.attempts for key in attempt.card_ids]

    @property
    def provider_calls(self) -> int:
        return len(self.attempts)

    @property
    def raw_valid(self) -> bool | None:
        return self.attempts[-1].raw_valid if self.attempts else None

    @property
    def fallback_used(self) -> bool:
        return self.error_code is not None

    @property
    def source(self) -> str:
        return "rule_based" if self.fallback_used else "mock"


class TriageService:
    def __init__(
        self,
        catalog: CardCatalog,
        factory: ProviderFactory | None,
        algorithm: str = "base",
    ) -> None:
        if algorithm not in ("base", "agent"):
            raise ValueError("Invalid triage algorithm")
        self._catalog = catalog
        self._factory = factory
        self._algorithm = algorithm
        self._rules = RuleBasedClassifier()

    def run(
        self,
        title: str | None,
        description: str | None,
        *,
        started: float | None = None,
    ) -> TriageRun:
        if started is None:
            started = perf_counter()
        title = _CONTACT.sub("[контакт]", title or "")
        description = _CONTACT.sub("[контакт]", description or "")
        agent = self._algorithm == "agent"
        cards = [] if agent else self._catalog.select(title, description)
        selected = [card.id for card in cards]
        state = None
        error: Failure | None = "disabled"
        if self._factory is not None:
            state = Execution(title, description, self._factory(), 2 if agent else 1)
            try:
                if agent:
                    suggestion = run_agent(state, self._catalog)
                else:
                    prompt = base_prompt(title, description, cards)
                    suggestion = state.ask(prompt, selected, parse_suggestion)
                error = None
            except TimeoutError:
                error = "timeout"
            except ProviderUnavailable:
                error = "unavailable"
            except InvalidOutput:
                error = "invalid_output"
        if error is not None:
            suggestion = self._rules.classify(title, description)
        return TriageRun(
            suggestion=suggestion,
            selected_card_ids=selected,
            attempts=state.attempts if state else [],
            error_code=error,
            algorithm=self._algorithm,
            provider="mock" if state else "disabled",
            prompt_version=AGENT_VERSION if agent else BASE_VERSION,
            actions=state.actions if state else [],
            latency_ms=(perf_counter() - started) * 1000,
        )
