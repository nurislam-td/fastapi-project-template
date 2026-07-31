from features.incidents.api.error_status_codes import (
    APPLICATION_ERROR_STATUS_CODES,
)
from shared.contrib.api import APIRouteWithApplicationError


class IncidentAPIRoute(APIRouteWithApplicationError):  # noqa: N818
    application_error_status_codes = APPLICATION_ERROR_STATUS_CODES
