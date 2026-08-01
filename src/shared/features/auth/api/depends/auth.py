from typing import Annotated

from diwire import Injected, Scope, resolver_context
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from shared.features.auth.application.dto.user import AuthenticatedUserDTO
from shared.features.auth.application.exceptions import UserNotAuthenticatedError
from shared.features.auth.application.use_cases.authenticate_user import (
    AuthenticateUserHandler,
)

BEARER_AUTH_SCHEME_NAME = "BearerAuth"

bearer = HTTPBearer(
    auto_error=False,
    bearerFormat="JWT",
    description="Enter the JWT access token without the Bearer prefix.",
    scheme_name=BEARER_AUTH_SCHEME_NAME,
)


async def get_current_token(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(bearer),
    ],
) -> str:
    if credentials is None:
        raise UserNotAuthenticatedError
    return credentials.credentials


@resolver_context.inject(scope=Scope.REQUEST)
async def validate_token(
    token: Annotated[str, Depends(get_current_token)],
    handler: Injected[AuthenticateUserHandler],
) -> AuthenticatedUserDTO:
    return await handler.call(token)
