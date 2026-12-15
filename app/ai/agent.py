"""Two explicit steps, one application-owned card lookup, no retry loop."""

from app.ai.base import Execution, validate_raw
from app.ai.cards import CardCatalog
from app.ai.prompts import agent_prompt
from app.ai.schemas import FIRST_ACTION, Finish, ReadCard, Suggestion


def first_action(raw: object) -> Finish | ReadCard:
    return validate_raw(raw, FIRST_ACTION.validate_json)


def finish_only(raw: object) -> Finish:
    return validate_raw(raw, Finish.model_validate_json)


def run_agent(state: Execution, catalog: CardCatalog) -> Suggestion:
    prompt = agent_prompt(state.title, state.description)
    decision = state.ask(prompt, [], first_action)
    state.actions.append(decision.action)
    if isinstance(decision, Finish):
        return decision.suggestion

    card = catalog.lookup(decision.card_id)
    prompt = agent_prompt(state.title, state.description, card)
    final = state.ask(prompt, [card.id], finish_only)
    state.actions.append(final.action)
    return final.suggestion
