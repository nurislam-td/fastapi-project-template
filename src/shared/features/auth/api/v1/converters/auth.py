from shared.features.auth.api.v1.schemas import SignUpSchema
from shared.features.auth.application.dto.user import SignUpDTO


def signup_converter(schema: SignUpSchema) -> SignUpDTO:
    return SignUpDTO(
        email=str(schema.email),
        password=schema.password,
        first_name=schema.first_name,
        last_name=schema.last_name,
        gender=schema.gender,
        age=schema.age,
    )
