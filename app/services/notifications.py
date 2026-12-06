"""Student dashboard and explicit notification reads."""

from pathlib import Path

from app.clock import format_utc
from app.data.applications import list_owned_applications
from app.data.notifications import (
    find_owned_notification,
    latest_owned_unread,
    mark_notification_read,
)
from app.data.uow import read_transaction
from app.services.applications import _representation
from app.services.auth import RoleForbidden, SignupService


class NotificationNotFound(Exception):
    """The notification is absent from the student's scope."""


class NotificationInputInvalid(Exception):
    """A scoped mark-read request contains unexpected input."""


class NotificationService:
    def __init__(self, path: Path, auth: SignupService) -> None:
        self._path = path
        self._auth = auth

    def dashboard(self, digest: bytes) -> dict[str, object]:
        with read_transaction(self._path) as connection:
            student, _ = self._auth._session(connection, digest)
            if student.role != "Student":
                raise RoleForbidden
            applications = [
                _representation(row, row["internship_id"], row["title"], row["company_name"])
                for row in list_owned_applications(connection, student.account_id)
            ]
            unread = latest_owned_unread(connection, student.account_id)
            latest = None
            if unread is not None:
                reference = unread["application_reference"]
                latest = {
                    "notification_id": unread["notification_id"],
                    "application_reference": reference,
                    "internship_title": unread["internship_title"],
                    "application_details_url": f"/api/v1/students/me/applications/{reference}",
                }
            return {
                "applications": applications,
                "unread_count": unread["unread_count"] if unread is not None else 0,
                "latest_unread": latest,
            }

    def mark_read(
        self, digest: bytes, notification_id: int, *, unexpected_input: bool,
    ) -> dict[str, object]:
        with self._auth._write() as connection:
            student, now = self._auth._session(connection, digest)
            if student.role != "Student":
                raise RoleForbidden
            notification = find_owned_notification(connection, student.account_id, notification_id)
            if notification is None:
                raise NotificationNotFound
            if unexpected_input:
                raise NotificationInputInvalid
            read_at = notification["read_at"]
            if read_at is None:
                read_at = format_utc(now)
                if not mark_notification_read(connection, student.account_id, notification_id, read_at):
                    raise RuntimeError("Owned unread notification could not be updated")
        return {"notification_id": notification_id, "read_at": read_at}
