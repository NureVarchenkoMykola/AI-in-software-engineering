"""Shared deadline and application eligibility rules."""

from datetime import date, datetime
from typing import Literal
from zoneinfo import ZoneInfo

from app.clock import KYIV_TIME_ZONE, as_utc

ApplyBlockReason = Literal["CLOSED", "DEADLINE_EXPIRED", "ALREADY_ACCEPTED", "ACTIVE_APPLICATION"]


def deadline_expired(deadline: str | None, now: datetime) -> bool:
    if deadline is None:
        return False
    today = as_utc(now).astimezone(ZoneInfo(KYIV_TIME_ZONE)).date()
    return today > date.fromisoformat(deadline)


def apply_block_reason(
    status: str, expired: bool, blocking_application_status: str | None
) -> ApplyBlockReason | None:
    """Evaluate an already visible Published or Closed internship."""
    if status == "Closed":
        return "CLOSED"
    if status != "Published":
        raise ValueError("Eligibility requires a visible internship")
    if expired:
        return "DEADLINE_EXPIRED"
    if blocking_application_status == "Accepted":
        return "ALREADY_ACCEPTED"
    if blocking_application_status is not None:
        return "ACTIVE_APPLICATION"
    return None
