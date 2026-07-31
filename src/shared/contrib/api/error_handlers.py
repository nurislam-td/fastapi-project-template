from collections.abc import Mapping

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from shared.contrib.application.exceptions import AppError

type ApplicationErrorStatusCodes = Mapping[type[AppError], int]


class ApplicationErrorResponse(BaseModel):
    reason_code: str
    message: str


def register_application_error_handler(
    app: FastAPI,
    status_codes: Mapping[type[AppError], int],
) -> None:
    @app.exception_handler(AppError)
    async def handle_application_error(
        _request: Request,
        error: AppError,
    ) -> JSONResponse:
        response = ApplicationErrorResponse(
            reason_code=error.reason_code,
            message=error.message,
        )
        return JSONResponse(
            status_code=status_codes.get(
                type(error),
                status.HTTP_500_INTERNAL_SERVER_ERROR,
            ),
            content=response.model_dump(),
        )
