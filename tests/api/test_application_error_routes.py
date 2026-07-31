# ruff: noqa: N818, PT009, PT027

import unittest
from dataclasses import dataclass
from typing import ClassVar, Literal

from fastapi import APIRouter, FastAPI, status

from features.incidents.api import router as incidents_router
from shared.contrib.api import APIRouteWithApplicationError, raises
from shared.contrib.application.exceptions import AppError


@dataclass(frozen=True, eq=False, slots=True)
class FirstConflictError(AppError):
    reason_code: ClassVar[Literal["FIRST_CONFLICT"]] = "FIRST_CONFLICT"


@dataclass(frozen=True, eq=False, slots=True)
class SecondConflictError(AppError):
    reason_code: ClassVar[Literal["SECOND_CONFLICT"]] = "SECOND_CONFLICT"


@dataclass(frozen=True, eq=False, slots=True)
class NotFoundError(AppError):
    reason_code: ClassVar[Literal["NOT_FOUND"]] = "NOT_FOUND"


class ConfiguredAPIRoute(APIRouteWithApplicationError):
    application_error_status_codes: ClassVar = {
        FirstConflictError: status.HTTP_409_CONFLICT,
        SecondConflictError: status.HTTP_409_CONFLICT,
        NotFoundError: status.HTTP_404_NOT_FOUND,
    }


class ApplicationErrorRouteTestCase(unittest.TestCase):
    def test_declared_errors_are_added_to_openapi(self) -> None:
        router = APIRouter(route_class=ConfiguredAPIRoute)

        @router.get("/resource")
        @raises(FirstConflictError, SecondConflictError, NotFoundError)
        async def get_resource() -> dict[str, str]:
            return {"status": "ok"}

        app = FastAPI()
        app.include_router(router)

        schema = app.openapi()
        responses = schema["paths"]["/resource"]["get"]["responses"]
        conflict_schema = responses["409"]["content"]["application/json"]["schema"]

        self.assertEqual(
            conflict_schema["discriminator"]["propertyName"],
            "reason_code",
        )
        self.assertEqual(
            {item["$ref"] for item in conflict_schema["oneOf"]},
            {
                "#/components/schemas/FirstConflictErrorResponse",
                "#/components/schemas/SecondConflictErrorResponse",
            },
        )
        self.assertEqual(
            responses["404"]["content"]["application/json"]["schema"],
            {"$ref": "#/components/schemas/NotFoundErrorResponse"},
        )
        self.assertEqual(
            schema["components"]["schemas"]["FirstConflictErrorResponse"]["properties"][
                "reason_code"
            ]["const"],
            "FIRST_CONFLICT",
        )
        self.assertEqual(
            schema["components"]["schemas"]["FirstConflictErrorResponse"]["properties"][
                "message"
            ]["type"],
            "string",
        )

    def test_unregistered_declared_error_is_rejected(self) -> None:
        class EmptyAPIRoute(APIRouteWithApplicationError):
            application_error_status_codes: ClassVar = {}

        router = APIRouter(route_class=EmptyAPIRoute)

        with self.assertRaisesRegex(
            TypeError,
            "NotFoundError.*not registered",
        ):

            @router.get("/resource")
            @raises(NotFoundError)
            async def get_resource() -> None:
                return None

    def test_reason_code_must_be_a_literal(self) -> None:
        @dataclass(frozen=True, eq=False, slots=True)
        class InvalidError(AppError):
            reason_code: ClassVar[str] = "INVALID"

        with self.assertRaisesRegex(
            TypeError,
            "InvalidError.reason_code must be a Literal",
        ):

            class InvalidAPIRoute(APIRouteWithApplicationError):
                application_error_status_codes: ClassVar = {
                    InvalidError: status.HTTP_409_CONFLICT,
                }

    def test_configured_subclass_requires_status_codes(self) -> None:
        with self.assertRaisesRegex(
            TypeError,
            "MissingConfigurationAPIRoute.*application_error_status_codes",
        ):

            class MissingConfigurationAPIRoute(APIRouteWithApplicationError):
                pass

    def test_incident_routes_declare_their_application_errors(self) -> None:
        app = FastAPI()
        app.include_router(incidents_router)

        responses = app.openapi()["paths"]["/incidents/v1/{incident_id}/assign"][
            "post"
        ]["responses"]

        self.assertIn("404", responses)
        self.assertIn("409", responses)
        self.assertIn("422", responses)
        validation_schema = responses["422"]["content"]["application/json"]["schema"]
        self.assertEqual(
            {item["$ref"] for item in validation_schema["anyOf"]},
            {
                "#/components/schemas/FastAPIHTTPValidationError",
                "#/components/schemas/InvalidIncidentAssignmentErrorResponse",
            },
        )
