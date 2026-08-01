from dataclasses import dataclass

from shared.contrib.application.use_case import IHandler
from shared.features.auth.application.converters import authenticated_user_converter
from shared.features.auth.application.dto.user import AuthenticatedUserDTO
from shared.features.auth.application.exceptions import UserNotAuthenticatedError
from shared.features.auth.application.ports.jwt import IJwtDecoder, InvalidTokenError
from shared.features.user.application.ports.repo import IUserRepo


@dataclass(frozen=True, slots=True)
class AuthenticateUserHandler(IHandler):
    jwt_decoder: IJwtDecoder
    user_repo: IUserRepo

    async def call(self, access_token: str) -> AuthenticatedUserDTO:
        try:
            payload = self.jwt_decoder.decode_access(access_token)
        except InvalidTokenError as error:
            raise UserNotAuthenticatedError from error

        user = await self.user_repo.get_maybe_user_by_id(payload.user_id)
        if user is None:
            raise UserNotAuthenticatedError
        return authenticated_user_converter(user)
