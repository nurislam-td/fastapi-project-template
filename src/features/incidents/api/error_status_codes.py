from fastapi import status

from features.incidents.application.exceptions import (
    ConcurrentIncidentUpdateError,
    IncidentNotFoundError,
    InvalidDuplicateIncidentError,
    InvalidIncidentAssignmentError,
    InvalidIncidentDataError,
    InvalidIncidentTransitionError,
)
from shared.contrib.api import ApplicationErrorStatusCodes

APPLICATION_ERROR_STATUS_CODES: ApplicationErrorStatusCodes = {
    IncidentNotFoundError: status.HTTP_404_NOT_FOUND,
    InvalidIncidentTransitionError: status.HTTP_409_CONFLICT,
    InvalidIncidentAssignmentError: status.HTTP_422_UNPROCESSABLE_CONTENT,
    InvalidDuplicateIncidentError: status.HTTP_409_CONFLICT,
    ConcurrentIncidentUpdateError: status.HTTP_409_CONFLICT,
    InvalidIncidentDataError: status.HTTP_422_UNPROCESSABLE_CONTENT,
}
