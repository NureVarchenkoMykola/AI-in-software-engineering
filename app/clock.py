"""Clock primitives for canonical UTC timestamps and Kyiv calendar dates."""

from collections.abc import Callable
from datetime import UTC, date, datetime
from zoneinfo import ZoneInfo

KYIV_TIME_ZONE = "Europe/Kyiv"


def _system_now() -> datetime:
    return datetime.now(UTC)


def as_utc(value: datetime) -> datetime:
    """Convert an aware timestamp to UTC without assuming a zone for naive input."""
    if value.utcoffset() is None:
        raise ValueError("An aware timestamp is required")
    return value.astimezone(UTC)


def format_utc(value: datetime) -> str:
    """Serialize an aware timestamp with six fractional digits and a Z suffix."""
    return as_utc(value).isoformat(timespec="microseconds").replace("+00:00", "Z")


class Clock:
    def __init__(self, source: Callable[[], datetime] = _system_now) -> None:
        self._source = source

    def now(self) -> datetime:
        return as_utc(self._source())

    def kyiv_date(self) -> date:
        return self.now().astimezone(ZoneInfo(KYIV_TIME_ZONE)).date()
