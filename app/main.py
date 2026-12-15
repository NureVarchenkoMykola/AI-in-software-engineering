"""FastAPI factory and API-01 readiness endpoint."""

import sqlite3
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from functools import partial
from pathlib import Path
from typing import Annotated, Literal
from zoneinfo import ZoneInfoNotFoundError

from fastapi import Depends, FastAPI, Request, Response
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from starlette.exceptions import HTTPException

from app.ai.adapter import demo_provider
from app.ai.cards import CardCatalog
from app.api.applications import application_router
from app.api.auth import signup_router
from app.api.http import handle_http_exception
from app.api.internships import internship_router
from app.api.notifications import notification_router
from app.api.profile import profile_router
from app.api.triage import triage_router
from app.clock import Clock
from app.config import AppConfig
from app.data.db import initialize_db
from app.data.uow import read_transaction
from app.services.auth import SignupService
from app.services.internships import InternshipService
from app.services.triage import ProviderFactory, TriageService

_NO_STORE = {"Cache-Control": "no-store"}


class HealthResponse(BaseModel):
    status: Literal["ok"] = "ok"


class ErrorResponse(BaseModel):
    code: str
    message: str


def _error(status: int, code: str, message: str) -> JSONResponse:
    body = ErrorResponse(code=code, message=message)
    return JSONResponse(body.model_dump(), status_code=status, headers=_NO_STORE)


def _check_database(path: Path) -> None:
    if not path.is_file():
        raise FileNotFoundError("SQLite database file is unavailable")
    with read_transaction(path) as connection:
        connection.execute("SELECT id FROM user_account LIMIT 1").fetchone()


async def _has_unexpected_input(request: Request) -> bool:
    if request.query_params:
        return True
    async for chunk in request.stream():
        if chunk:
            return True
    return False


def create_app(
    config: AppConfig | None = None,
    *,
    clock: Clock | None = None,
    triage_factory: ProviderFactory | None = None,
) -> FastAPI:
    """Build the app. SQLite is initialized only when its lifespan starts."""
    settings = AppConfig.from_env() if config is None else config
    app_clock = Clock() if clock is None else clock

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        app_clock.kyiv_date()
        await run_in_threadpool(initialize_db, settings.db_path)
        await run_in_threadpool(_check_database, settings.db_path)
        app.state.ready = True
        try:
            yield
        finally:
            app.state.ready = False

    app = FastAPI(title="Student Internship Manager", lifespan=lifespan)
    app.add_exception_handler(HTTPException, handle_http_exception)
    app.state.ready = False
    auth = SignupService(settings.db_path, app_clock)
    app.include_router(signup_router(auth))
    app.include_router(application_router(settings.db_path, auth))
    app.include_router(internship_router(settings.db_path, auth))
    app.include_router(notification_router(settings.db_path, auth))
    app.include_router(profile_router(settings.db_path, auth))
    factory = None
    if settings.triage_provider == "mock":
        factory = (
            triage_factory
            if triage_factory is not None
            else partial(demo_provider, agent=settings.triage_algorithm == "agent")
        )
    triage = TriageService(CardCatalog.load(), factory, settings.triage_algorithm)
    app.include_router(
        triage_router(auth, InternshipService(settings.db_path, auth), triage)
    )

    @app.get(
        "/health",
        operation_id="health",
        response_model=HealthResponse,
        responses={
            422: {"model": ErrorResponse},
            500: {"model": ErrorResponse},
        },
    )
    def health(
        response: Response,
        unexpected_input: Annotated[bool, Depends(_has_unexpected_input)],
    ) -> HealthResponse | JSONResponse:
        if unexpected_input:
            return _error(422, "VALIDATION_ERROR", "Некоректні вхідні дані")
        if not app.state.ready:
            return _error(500, "INTERNAL_ERROR", "Внутрішня помилка системи")
        try:
            _check_database(settings.db_path)
        except OSError, sqlite3.Error, RuntimeError:
            return _error(500, "INTERNAL_ERROR", "Внутрішня помилка системи")
        try:
            app_clock.kyiv_date()
        except ValueError, ZoneInfoNotFoundError:
            return _error(
                500, "CLOCK_UNSAFE", "Тимчасово неможливо безпечно виконати операцію"
            )
        response.headers.update(_NO_STORE)
        return HealthResponse()

    return app
