from fastapi import FastAPI

from features.incidents.api.error_status_codes import (
    APPLICATION_ERROR_STATUS_CODES as INCIDENT_ERROR_STATUS_CODES,
)
from shared.contrib.api import (
    ApplicationErrorStatusCodes,
    register_application_error_handler,
)
from shared.features.auth.api.error_status_codes import (
    APPLICATION_ERROR_STATUS_CODES as AUTH_ERROR_STATUS_CODES,
)
from shared.features.user.api.error_status_codes import (
    APPLICATION_ERROR_STATUS_CODES as USER_ERROR_STATUS_CODES,
)

APPLICATION_ERROR_STATUS_CODES: ApplicationErrorStatusCodes = {
    **INCIDENT_ERROR_STATUS_CODES,
    **AUTH_ERROR_STATUS_CODES,
    **USER_ERROR_STATUS_CODES,
}


def register_error_handlers(app: FastAPI) -> None:
    register_application_error_handler(app, APPLICATION_ERROR_STATUS_CODES)
