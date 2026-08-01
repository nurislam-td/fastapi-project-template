from shared.features.user.application.dto.user import CreateUserDTO
from shared.features.user.infrastructure.models import User


def create_user_converter(user: CreateUserDTO) -> User:
    return User(
        email=user.email,
        password=user.password,
        first_name=user.first_name,
        last_name=user.last_name,
        gender=user.gender,
        age=user.age,
    )
