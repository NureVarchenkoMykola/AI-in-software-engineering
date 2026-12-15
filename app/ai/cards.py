"""Validated local rule catalogue. Only the application chooses the file."""

import re
from pathlib import Path
from unicodedata import normalize

from pydantic import TypeAdapter

from app.ai.schemas import CARD_IDS, CATEGORY_ORDER, CategoryCard

_CARD_FILE = Path(__file__).resolve().parents[2] / "data" / "category_cards.json"


def tokens(text: str) -> list[str]:
    return re.findall(r"[^\W_]+", normalize("NFKC", text).casefold())


class CardCatalog:
    def __init__(self, cards: tuple[CategoryCard, ...]) -> None:
        self._cards = {card.id: card for card in cards}
        if len(cards) != len(CARD_IDS) or set(self._cards) != set(CARD_IDS.values()):
            raise ValueError("Expected exactly one card per category")

    @classmethod
    def from_json(cls, raw: bytes) -> "CardCatalog":
        return cls(
            TypeAdapter(tuple[CategoryCard, ...]).validate_json(raw, strict=True)
        )

    @classmethod
    def load(cls) -> "CardCatalog":
        return cls.from_json(_CARD_FILE.read_bytes())

    def lookup(self, card_id: str) -> CategoryCard:
        return self._cards[card_id]

    def scores(self, title: str, description: str) -> dict[str, int]:
        words = set(tokens(f"{title} {description}"))

        def matches(key: str) -> bool:
            key = normalize("NFKC", key).casefold()
            if key.endswith("*"):
                return any(word.startswith(key[:-1]) for word in words)
            return key in words

        return {
            card_id: sum(matches(key) for key in self.lookup(card_id).keywords)
            for card_id in (CARD_IDS[category] for category in CATEGORY_ORDER)
        }

    def select(self, title: str, description: str) -> list[CategoryCard]:
        scores = self.scores(title, description)
        positive = [CARD_IDS[c] for c in CATEGORY_ORDER if scores[CARD_IDS[c]]]
        positive.sort(key=scores.__getitem__, reverse=True)
        return [self.lookup(key) for key in positive[:2] or [CARD_IDS["other"]]]
