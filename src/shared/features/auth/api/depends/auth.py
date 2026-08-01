from typing import Annotated

from diwire import Injected, Scope, resolver_context
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from shared.features.auth.application.exceptions import UserNotAuthenticatedError
from shared.features.auth.application.use_cases.authenticate_user import (
    AuthenticateUserHandler,
)
from shared.features.user.application.dto.user import UserDTO

bearer = HTTPBearer(auto_error=False)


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
) -> UserDTO:
    return await handler.call(token)
