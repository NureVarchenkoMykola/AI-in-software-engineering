"""Strict data shared by offline triage and future provider adapters."""

from typing import Literal, Self, get_args

from pydantic import BaseModel, ConfigDict, Field, model_validator

type Category = Literal["account", "backend", "frontend", "other"]
type Priority = Literal["low", "medium", "high"]
CATEGORY_ORDER = get_args(Category.__value__)
CARD_IDS = {category: f"C-{category.upper()}" for category in CATEGORY_ORDER}
SUMMARY_LIMIT = 160


class Suggestion(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, str_strip_whitespace=True)

    category: Category
    priority: Priority
    summary: str = Field(min_length=1, max_length=SUMMARY_LIMIT)


class CategoryCard(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, frozen=True)

    id: str
    category: Category
    text: str = Field(min_length=1)
    keywords: tuple[str, ...] = Field(min_length=1)

    @model_validator(mode="after")
    def check_card(self) -> Self:
        if self.id != CARD_IDS[self.category]:
            raise ValueError("Card ID must match its category")
        if not self.text.strip() or any(
            not key.removesuffix("*").isalpha() for key in self.keywords
        ):
            raise ValueError("Expected rule text and words with optional trailing *")
        if len(set(self.keywords)) != len(self.keywords):
            raise ValueError("Duplicate keyword")
        return self
