from shared.contrib.api import APIRouteWithApplicationError
from shared.features.auth.api.error_status_codes import (
    APPLICATION_ERROR_STATUS_CODES,
)


class AuthAPIRoute(APIRouteWithApplicationError):  # noqa: N818
    application_error_status_codes = APPLICATION_ERROR_STATUS_CODES
