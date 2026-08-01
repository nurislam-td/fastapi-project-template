from shared.features.auth.application.dto.user import (
    AuthenticatedUserDTO,
    Gender,
)
from shared.features.user.application.dto.user import UserDTO


def authenticated_user_converter(user: UserDTO) -> AuthenticatedUserDTO:
    return AuthenticatedUserDTO(
        id=user.id,
        email=user.email,
        first_name=user.first_name,
        last_name=user.last_name,
        gender=Gender(user.gender.value),
        age=user.age,
    )
