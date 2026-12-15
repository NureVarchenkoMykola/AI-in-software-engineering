"""Application settings for the SQLite-backed service."""

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Self


@dataclass(frozen=True, slots=True)
class AppConfig:
    db_path: Path
    triage_provider: str = "disabled"
    triage_algorithm: str = "base"

    def __post_init__(self) -> None:
        if self.triage_provider not in ("disabled", "mock"):
            raise ValueError("SIM_TRIAGE_PROVIDER must be disabled or mock")
        if self.triage_algorithm == "agent":
            raise ValueError("SIM_TRIAGE_ALGORITHM=agent is not implemented")
        if self.triage_algorithm != "base":
            raise ValueError("SIM_TRIAGE_ALGORITHM must be base")
        if self.db_path == Path("."):
            raise ValueError("A SQLite database file path is required")
        object.__setattr__(self, "db_path", self.db_path.absolute())

    @classmethod
    def from_env(cls) -> Self:
        db_path = os.environ.get("SIM_DB_PATH")
        if not db_path or not db_path.strip():
            raise ValueError("SIM_DB_PATH must specify a SQLite database file")
        return cls(
            db_path=Path(db_path),
            triage_provider=os.environ.get("SIM_TRIAGE_PROVIDER", "disabled"),
            triage_algorithm=os.environ.get("SIM_TRIAGE_ALGORITHM", "base"),
        )
