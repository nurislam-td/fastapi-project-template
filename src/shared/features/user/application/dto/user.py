from enum import StrEnum, auto
from uuid import UUID

from shared.contrib.application.dto import DTO, dto


class Gender(StrEnum):
    MALE = auto()
    FEMALE = auto()
    OTHER = auto()


@dto
class UserDTO(DTO):
    id: UUID
    email: str
    password: bytes
    first_name: str
    last_name: str
    gender: Gender
    age: int | None = None


@dto
class CreateUserDTO(DTO):
    email: str
    password: bytes
    first_name: str
    last_name: str
    gender: Gender
    age: int | None = None
