from uuid import UUID

from shared.contrib.application.dto import DTO, dto


@dto
class JwtPairDTO(DTO):
    access_token: str
    refresh_token: str


@dto
class UserPayload(DTO):
    user_id: UUID
