"""Trusted-host maintenance commands. Credentials are prompted interactively."""

import argparse
import getpass
import sqlite3
import sys
import warnings
from collections.abc import Sequence
from pathlib import Path

from argon2.exceptions import HashingError, VerificationError

from app.clock import Clock
from app.config import AppConfig
from app.data.backup import create_backup, restore_isolated
from app.data.db import initialize_db
from app.services.auth import (
    STAFF_ROLES,
    BootstrapUnavailable,
    ClockUnsafe,
    CommitOutcomeUnknown,
    EmailConflict,
    InvalidCredentials,
    RoleForbidden,
    SignupService,
)


def _secret(prompt: str) -> str:
    with warnings.catch_warnings():
        # Refuse fallback to an input method that could echo the password.
        warnings.simplefilter("error", getpass.GetPassWarning)
        return getpass.getpass(prompt)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Local Student Internship Manager maintenance")
    commands = parser.add_subparsers(dest="command", required=True)
    bootstrap = commands.add_parser("bootstrap-admin")
    bootstrap.add_argument(
        "--maintenance", action="store_true", required=True,
        help="Confirm that the API is stopped and the database is in maintenance mode",
    )
    provision = commands.add_parser("create-staff")
    provision.add_argument("--role", choices=STAFF_ROLES, required=True)
    commands.add_parser("purge-sessions", help="Remove one batch of retention-eligible sessions")
    backup = commands.add_parser("backup", help="Create a verified SQLite backup")
    backup.add_argument("--directory", type=Path, required=True, help="Protected backup directory")
    restore = commands.add_parser("restore-test", help="Prepare and verify a separate offline restore")
    restore.add_argument("--backup", type=Path, required=True)
    restore.add_argument("--destination", type=Path, required=True)
    restore.add_argument("--maintenance", action="store_true", required=True,
                         help="Confirm the API for the restore target is stopped")
    recovery = commands.add_parser("clock-recovery")
    recovery.add_argument(
        "--maintenance", action="store_true", required=True,
        help="Confirm that the API is stopped and the clock has been verified",
    )
    args = parser.parse_args(argv)

    try:
        path = AppConfig.from_env().db_path
        service = SignupService(path, Clock())
        if args.command == "bootstrap-admin":
            email = input("First administrator email: ")
            password = _secret("First administrator password: ")
            initialize_db(path)
            service.bootstrap(email, password)
        else:
            if not path.is_file():
                raise FileNotFoundError("Database unavailable")
            admin_email = input("Administrator email: ")
            admin_password = _secret("Administrator password: ")
            if args.command == "create-staff":
                email = input("New staff email: ")
                password = _secret("New staff password: ")
                service.provision_staff(admin_email, admin_password, email, password, args.role)
            elif args.command == "purge-sessions":
                service.purge_sessions(admin_email, admin_password)
            elif args.command == "backup":
                now = service.authorize_database_maintenance(admin_email, admin_password)
                create_backup(path, args.directory, now)
            elif args.command == "restore-test":
                now = service.authorize_database_maintenance(admin_email, admin_password)
                restore_isolated(path, args.backup, args.destination, now)
            else:
                service.revoke_sessions_after_clock_recovery(admin_email, admin_password)
    except CommitOutcomeUnknown:
        print("Commit outcome unknown. Verify the current state before repeating.", file=sys.stderr)
        return 1
    except (
        BootstrapUnavailable, ClockUnsafe, EmailConflict, InvalidCredentials, RoleForbidden,
        EOFError, KeyboardInterrupt, ValueError, OSError, RuntimeError, sqlite3.Error,
        getpass.GetPassWarning, HashingError, VerificationError,
    ):
        print("Maintenance command failed.", file=sys.stderr)
        return 1

    print("Maintenance command completed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
