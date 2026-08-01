from enum import StrEnum, auto
from uuid import UUID

from shared.contrib.application.dto import DTO, dto


class Gender(StrEnum):
    MALE = auto()
    FEMALE = auto()
    OTHER = auto()


@dto
class SignUpDTO(DTO):
    email: str
    password: str
    first_name: str
    last_name: str
    gender: Gender
    age: int | None = None


@dto
class AuthenticatedUserDTO(DTO):
    id: UUID
    email: str
    first_name: str
    last_name: str
    gender: Gender
    age: int | None = None


@dto
class CurrentUserDTO(DTO):
    id: UUID
    email: str
    first_name: str
    last_name: str
    gender: Gender
    age: int | None = None
