from typing import Any

from fastapi import FastAPI

from shared.features.auth.api.depends import BEARER_AUTH_SCHEME_NAME, bearer

OpenAPISchema = dict[str, Any]


def configure_bearer_auth_openapi(app: FastAPI) -> None:
    default_openapi = app.openapi

    def openapi() -> OpenAPISchema:
        schema = default_openapi()
        components = schema.setdefault("components", {})
        security_schemes = components.setdefault("securitySchemes", {})
        security_schemes[BEARER_AUTH_SCHEME_NAME] = bearer.model.model_dump(
            by_alias=True,
            exclude_none=True,
            mode="json",
        )
        return schema

    app.openapi = openapi
