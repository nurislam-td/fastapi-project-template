from typing import Any, Protocol

from shared.features.auth.application.dto.jwt import JwtPairDTO, UserPayload


class InvalidTokenError(Exception):
    pass


class IJwtEncoder(Protocol):
    def create_pair(self, payload: dict[str, Any]) -> JwtPairDTO: ...
    def create_user_tokens(self, payload: UserPayload) -> JwtPairDTO: ...


class IJwtDecoder(Protocol):
    def decode_refresh(self, refresh_token: str) -> dict[str, Any]: ...
    def decode_access(self, access_token: str) -> UserPayload: ...
