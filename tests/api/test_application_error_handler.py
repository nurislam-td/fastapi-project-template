# ruff: noqa: PT009

import json
import unittest

from fastapi import FastAPI, status
from starlette.requests import Request

from setup.api.error_handlers import register_error_handlers
from shared.contrib.application.exceptions import AppError
from shared.features.auth.application.exceptions import IncorrectPasswordError
from shared.features.user.application.exceptions import (
    UserAlreadyExistsError,
    UserNotExistsError,
)


class ApplicationErrorHandlerTestCase(unittest.IsolatedAsyncioTestCase):
    async def test_application_errors_have_a_common_response(self) -> None:
        cases: list[tuple[AppError, int]] = [
            (UserNotExistsError(id=1), status.HTTP_404_NOT_FOUND),
            (UserAlreadyExistsError(id=1), status.HTTP_409_CONFLICT),
            (IncorrectPasswordError(), status.HTTP_401_UNAUTHORIZED),
            (AppError(), status.HTTP_500_INTERNAL_SERVER_ERROR),
        ]
        app = FastAPI()
        register_error_handlers(app)
        handler = app.exception_handlers[AppError]
        request = Request({"type": "http"})

        for error, expected_status in cases:
            with self.subTest(error=error):
                response = await handler(request, error)

                self.assertEqual(response.status_code, expected_status)
                self.assertEqual(
                    json.loads(response.body),
                    {
                        "reason_code": error.reason_code,
                        "message": error.message,
                    },
                )
