from diwire import Injected, Scope, resolver_context
from fastapi import APIRouter, status

from shared.contrib.api import raises
from shared.features.auth.api.routes import AuthAPIRoute
from shared.features.auth.api.v1.converters import signup_converter
from shared.features.auth.api.v1.schemas import LoginSchema, SignUpSchema
from shared.features.auth.application.dto.jwt import JwtPairDTO
from shared.features.auth.application.exceptions import (
    IncorrectPasswordError,
    UserAlreadyExistsError,
    UserNotAuthenticatedError,
)
from shared.features.auth.application.use_cases.login import LoginHandler
from shared.features.auth.application.use_cases.signup import SignUpHandler

router = APIRouter(route_class=AuthAPIRoute)


@router.post("/login")
@raises(UserNotAuthenticatedError, IncorrectPasswordError)
@resolver_context.inject(scope=Scope.REQUEST)
async def login(login: LoginSchema, handler: Injected[LoginHandler]) -> JwtPairDTO:
    return await handler.call(email=login.email, password=login.password)


@router.post("/signup", status_code=status.HTTP_201_CREATED)
@raises(UserAlreadyExistsError)
@resolver_context.inject(scope=Scope.REQUEST)
async def signup(signup: SignUpSchema, handler: Injected[SignUpHandler]) -> JwtPairDTO:
    return await handler.call(signup_converter(signup))
