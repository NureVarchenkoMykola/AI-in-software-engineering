"""Bearer parsing and reusable authorization gates."""

import re
from collections.abc import Callable

from fastapi import Request

from app.security import token_digest
from app.services.auth import AuthContext, AuthRequired, RoleForbidden, SignupService

_BEARER = re.compile(r"(?i:Bearer) ([A-Za-z0-9_-]{43})")


def bearer_digest(request: Request) -> bytes:
    headers = request.headers.getlist("authorization")
    match = _BEARER.fullmatch(headers[0]) if len(headers) == 1 else None
    if match is None:
        raise AuthRequired
    return token_digest(match[1])


def require_roles(service: SignupService, *roles: str) -> Callable[[Request], AuthContext]:
    def authorize(request: Request) -> AuthContext:
        context = service.authenticate(bearer_digest(request))
        if roles and context.role not in roles:
            raise RoleForbidden
        return context

    return authorize
