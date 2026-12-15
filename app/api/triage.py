"""API-27. Validate transport before role and owner checks."""

from time import perf_counter
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Path, Request, Response
from fastapi.security import HTTPBearer
from pydantic import BaseModel, ConfigDict, Field

from app.ai.schemas import Suggestion
from app.api.dependencies import bearer_digest, require_roles
from app.api.errors import NO_STORE, AuthErrorResponse, AuthRoute, error_response
from app.api.http import not_found, positive_id
from app.services.auth import SignupService
from app.services.internships import InternshipNotFound, InternshipService
from app.services.triage import Failure, TriageService


class TriageResponse(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    internship_id: int = Field(gt=0)
    suggestion: Suggestion
    source: Literal["mock", "rule_based"]
    fallback_used: bool
    error_code: Failure | None
    needs_review: Literal[True]
    selected_card_ids: list[str] = Field(min_length=1, max_length=2)
    retrieved_card_ids: list[str] = Field(max_length=2)
    provider_calls: int = Field(ge=0, le=1)
    latency_ms: float = Field(ge=0, allow_inf_nan=False)


class TriageRoute(AuthRoute):
    def get_route_handler(self):
        handler = super().get_route_handler()

        async def route(request: Request) -> Response:
            request.state.started = perf_counter()
            identifier = positive_id(request.path_params["internship_id"])
            if identifier is None or request.query_params:
                return error_response(422, "VALIDATION_ERROR", "Некоректні вхідні дані")
            async for chunk in request.stream():
                if chunk:
                    return error_response(
                        422, "VALIDATION_ERROR", "Некоректні вхідні дані"
                    )
            return await handler(request)

        return route


def triage_router(
    auth: SignupService, internships: InternshipService, service: TriageService
) -> APIRouter:
    router = APIRouter(
        route_class=TriageRoute,
        dependencies=[
            Depends(HTTPBearer(auto_error=False)),
            Depends(require_roles(auth, "Company Representative")),
        ],
        responses={
            code: {"model": AuthErrorResponse} for code in (401, 403, 404, 422, 500)
        },
    )

    @router.post(
        "/api/v1/companies/me/internships/{internship_id}/triage",
        operation_id="triageInternship",
        response_model=TriageResponse,
    )
    def triage(
        internship_id: Annotated[int, Path(gt=0, le=2**63 - 1)],
        request: Request,
        response: Response,
    ):
        try:
            owned = internships.get(bearer_digest(request), internship_id)
        except InternshipNotFound:
            return not_found()
        run = service.run(owned["title"], owned["description"])
        response.headers.update(NO_STORE)
        return TriageResponse(
            internship_id=internship_id,
            suggestion=run.suggestion,
            source="mock" if run.error_code is None else "rule_based",
            fallback_used=run.error_code is not None,
            error_code=run.error_code,
            needs_review=True,
            selected_card_ids=run.selected_card_ids,
            retrieved_card_ids=run.retrieved_card_ids,
            provider_calls=run.provider_calls,
            latency_ms=(perf_counter() - request.state.started) * 1000,
        )

    return router
