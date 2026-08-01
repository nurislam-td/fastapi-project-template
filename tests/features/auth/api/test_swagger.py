# ruff: noqa: PT009

import unittest
from typing import Annotated

from fastapi import Depends, FastAPI

from setup.api.openapi import configure_bearer_auth_openapi
from shared.features.auth.api.depends import validate_token
from shared.features.user.application.dto.user import UserDTO


class SwaggerBearerAuthTestCase(unittest.TestCase):
    def test_registers_bearer_authorization_scheme(self) -> None:
        app = FastAPI(swagger_ui_parameters={"persistAuthorization": True})
        configure_bearer_auth_openapi(app)

        schema = app.openapi()

        self.assertEqual(
            schema["components"]["securitySchemes"]["BearerAuth"],
            {
                "type": "http",
                "description": "Enter the JWT access token without the Bearer prefix.",
                "scheme": "bearer",
                "bearerFormat": "JWT",
            },
        )
        self.assertTrue(app.swagger_ui_parameters["persistAuthorization"])

    def test_marks_only_operation_using_guard_as_protected(self) -> None:
        app = FastAPI()
        configure_bearer_auth_openapi(app)

        @app.get("/public")
        async def public() -> None:
            pass

        @app.get("/protected")
        async def protected(
            current_user: Annotated[UserDTO, Depends(validate_token)],
        ) -> None:
            del current_user

        schema = app.openapi()

        self.assertNotIn("security", schema["paths"]["/public"]["get"])
        self.assertEqual(
            schema["paths"]["/protected"]["get"]["security"],
            [{"BearerAuth": []}],
        )
