# ruff: noqa: PT009

import unittest

from fastapi import FastAPI

from shared.features.auth.api import router


class AuthRouterTestCase(unittest.TestCase):
    def test_application_errors_are_declared_in_openapi(self) -> None:
        app = FastAPI()
        app.include_router(router)

        schema = app.openapi()
        login_responses = schema["paths"]["/auth/v1/login"]["post"]["responses"]
        signup_responses = schema["paths"]["/auth/v1/signup"]["post"]["responses"]
        me_operation = schema["paths"]["/auth/v1/me"]["get"]

        login_error_schema = login_responses["401"]["content"]["application/json"][
            "schema"
        ]
        self.assertEqual(
            login_error_schema["discriminator"]["propertyName"],
            "reason_code",
        )
        self.assertEqual(
            {item["$ref"] for item in login_error_schema["oneOf"]},
            {
                "#/components/schemas/IncorrectPasswordErrorResponse",
                "#/components/schemas/UserNotAuthenticatedErrorResponse",
            },
        )
        self.assertEqual(
            signup_responses["409"]["content"]["application/json"]["schema"],
            {"$ref": "#/components/schemas/UserAlreadyExistsErrorResponse"},
        )
        self.assertEqual(
            schema["components"]["schemas"]["UserNotAuthenticatedErrorResponse"][
                "properties"
            ]["reason_code"]["const"],
            "USER_NOT_AUTHENTICATED",
        )
        self.assertEqual(me_operation["security"], [{"BearerAuth": []}])
        self.assertEqual(
            me_operation["responses"]["200"]["content"]["application/json"]["schema"],
            {"$ref": "#/components/schemas/CurrentUserDTO"},
        )
        self.assertEqual(
            me_operation["responses"]["401"]["content"]["application/json"]["schema"],
            {"$ref": "#/components/schemas/UserNotAuthenticatedErrorResponse"},
        )
        self.assertNotIn(
            "password",
            schema["components"]["schemas"]["CurrentUserDTO"]["properties"],
        )
