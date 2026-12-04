"""Application settings for the SQLite-backed service."""

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Self


@dataclass(frozen=True, slots=True)
class AppConfig:
    db_path: Path

    def __post_init__(self) -> None:
        if self.db_path == Path("."):
            raise ValueError("A SQLite database file path is required")
        object.__setattr__(self, "db_path", self.db_path.absolute())

    @classmethod
    def from_env(cls) -> Self:
        db_path = os.environ.get("SIM_DB_PATH")
        if not db_path or not db_path.strip():
            raise ValueError("SIM_DB_PATH must specify a SQLite database file")
        return cls(db_path=Path(db_path))
