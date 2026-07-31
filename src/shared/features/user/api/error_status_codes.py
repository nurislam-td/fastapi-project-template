from fastapi import status

from shared.contrib.api import ApplicationErrorStatusCodes
from shared.features.user.application.exceptions import (
    IncorrectPasswordError,
    UserAlreadyExistsError,
    UserNotExistsError,
)

APPLICATION_ERROR_STATUS_CODES: ApplicationErrorStatusCodes = {
    UserNotExistsError: status.HTTP_404_NOT_FOUND,
    UserAlreadyExistsError: status.HTTP_409_CONFLICT,
    IncorrectPasswordError: status.HTTP_401_UNAUTHORIZED,
}
