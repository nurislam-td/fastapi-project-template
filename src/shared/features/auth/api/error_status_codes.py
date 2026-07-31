from fastapi import status

from shared.contrib.api import ApplicationErrorStatusCodes
from shared.features.auth.application.exceptions import (
    IncorrectPasswordError,
    UserAlreadyExistsError,
    UserNotAuthenticatedError,
)

APPLICATION_ERROR_STATUS_CODES: ApplicationErrorStatusCodes = {
    UserNotAuthenticatedError: status.HTTP_401_UNAUTHORIZED,
    UserAlreadyExistsError: status.HTTP_409_CONFLICT,
    IncorrectPasswordError: status.HTTP_401_UNAUTHORIZED,
}
