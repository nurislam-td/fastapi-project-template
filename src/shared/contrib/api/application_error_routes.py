import inspect
from collections.abc import Callable, Mapping
from functools import cache, reduce
from operator import or_
from types import MappingProxyType
from typing import (
    Annotated,
    Any,
    ClassVar,
    Literal,
    ParamSpec,
    TypeVar,
    get_args,
    get_origin,
    get_type_hints,
)

from fastapi.routing import APIRoute
from pydantic import BaseModel, Field, create_model

from shared.contrib.application.exceptions import AppError

from .error_handlers import ApplicationErrorStatusCodes

_APPLICATION_ERROR_TYPES_ATTRIBUTE = "__application_error_types__"
_MIN_ERROR_STATUS_CODE = 400
_MAX_ERROR_STATUS_CODE = 600
_VALIDATION_ERROR_STATUS_CODE = 422

P = ParamSpec("P")
R = TypeVar("R")


class FastAPIValidationError(BaseModel):
    loc: list[str | int]
    msg: str
    type: str


class FastAPIHTTPValidationError(BaseModel):
    detail: list[FastAPIValidationError] = Field(default_factory=list)


def raises(
    *error_types: type[AppError],
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Declare the application errors that an endpoint can raise."""
    for error_type in error_types:
        if not isinstance(error_type, type) or not issubclass(error_type, AppError):
            msg = "raises() arguments must be AppError subclasses"
            raise TypeError(msg)

    def decorator(endpoint: Callable[P, R]) -> Callable[P, R]:
        declared_error_types = getattr(
            endpoint,
            _APPLICATION_ERROR_TYPES_ATTRIBUTE,
            (),
        )
        setattr(
            endpoint,
            _APPLICATION_ERROR_TYPES_ATTRIBUTE,
            tuple(dict.fromkeys((*declared_error_types, *error_types))),
        )
        return endpoint

    return decorator


def _extract_reason_code_literal(error_type: type[AppError]) -> object:
    own_annotations = inspect.get_annotations(error_type)
    if "reason_code" not in own_annotations:
        msg = (
            f"{error_type.__name__}.reason_code must be declared as "
            "ClassVar[Literal['...']]"
        )
        raise TypeError(msg)

    annotation = get_type_hints(error_type, include_extras=True)["reason_code"]
    if get_origin(annotation) is not ClassVar:
        msg = f"{error_type.__name__}.reason_code must be a ClassVar"
        raise TypeError(msg)

    literal_type = get_args(annotation)[0]
    if get_origin(literal_type) is not Literal:
        msg = f"{error_type.__name__}.reason_code must be a Literal"
        raise TypeError(msg)

    literal_values = get_args(literal_type)
    if len(literal_values) != 1 or not isinstance(literal_values[0], str):
        msg = (
            f"{error_type.__name__}.reason_code Literal must contain exactly one string"
        )
        raise TypeError(msg)

    literal_value = literal_values[0]
    if error_type.reason_code != literal_value:
        msg = (
            f"{error_type.__name__}.reason_code value must match its Literal "
            f"value {literal_value!r}"
        )
        raise TypeError(msg)

    return literal_type


@cache
def _create_application_error_response_model(
    error_type: type[AppError],
) -> type[BaseModel]:
    reason_code_literal = _extract_reason_code_literal(error_type)
    return create_model(
        f"{error_type.__name__}Response",
        reason_code=(reason_code_literal, ...),
        message=(str, ...),
    )


def _create_status_response_model(
    error_types: tuple[type[AppError], ...],
    status_code: int,
) -> object:
    response_models = tuple(
        _create_application_error_response_model(error_type)
        for error_type in error_types
    )
    if len(response_models) == 1:
        application_error_model: object = response_models[0]
    else:
        response_union = reduce(or_, response_models)
        application_error_model = Annotated[
            response_union,
            Field(discriminator="reason_code"),
        ]

    if status_code == _VALIDATION_ERROR_STATUS_CODE:
        return reduce(
            or_,
            (application_error_model, FastAPIHTTPValidationError),
        )
    return application_error_model


def _application_error_description(
    error_types: tuple[type[AppError], ...],
) -> str:
    reason_codes = ", ".join(error_type.reason_code for error_type in error_types)
    return f"Application errors: {reason_codes}"


class APIRouteWithApplicationError(APIRoute):
    """This only adds responses declared by raises() to a FastAPI route schema."""

    application_error_status_codes: ClassVar[ApplicationErrorStatusCodes]

    def __init_subclass__(cls) -> None:
        super().__init_subclass__()
        status_codes = getattr(cls, "application_error_status_codes", None)
        if status_codes is None:
            msg = f"{cls.__name__} must define application_error_status_codes"
            raise TypeError(msg)

        cls._validate_status_codes_mapper(status_codes)
        if "application_error_status_codes" in cls.__dict__:
            cls.application_error_status_codes = MappingProxyType(dict(status_codes))

    def __init__(
        self,
        path: str,
        endpoint: Callable[..., Any],
        **kwargs: Any,  # noqa: ANN401
    ) -> None:
        error_status_codes_mapper = getattr(
            type(self), "application_error_status_codes", None
        )
        if error_status_codes_mapper is None:
            msg = (
                "APIRouteWithApplicationError cannot be used directly; "
                "create a subclass with application_error_status_codes"
            )
            raise TypeError(msg)

        responses = dict(kwargs.pop("responses", None) or {})
        declared_error_types = getattr(
            endpoint,
            _APPLICATION_ERROR_TYPES_ATTRIBUTE,
            (),
        )
        errors_by_status_code = self._group_errors_by_status_code(
            declared_error_types,
            error_status_codes_mapper,
        )
        self._add_application_error_responses(responses, errors_by_status_code)

        super().__init__(path, endpoint, responses=responses, **kwargs)

    @staticmethod
    def _validate_status_codes_mapper(
        status_codes: Mapping[type[AppError], int],
    ) -> None:
        error_types_by_reason_code: dict[str, type[AppError]] = {}
        for error_type, status_code in status_codes.items():
            if not isinstance(error_type, type) or not issubclass(
                error_type,
                AppError,
            ):
                msg = "application_error_status_codes keys must be AppError subclasses"
                raise TypeError(msg)
            _extract_reason_code_literal(error_type)
            existing_error_type = error_types_by_reason_code.get(error_type.reason_code)
            if (
                existing_error_type is not None
                and existing_error_type is not error_type
            ):
                msg = (
                    f"Duplicate application error reason_code "
                    f"{error_type.reason_code!r}: {existing_error_type.__name__} "
                    f"and {error_type.__name__}"
                )
                raise TypeError(msg)
            error_types_by_reason_code[error_type.reason_code] = error_type
            if (
                not isinstance(status_code, int)
                or not _MIN_ERROR_STATUS_CODE <= status_code < _MAX_ERROR_STATUS_CODE
            ):
                msg = (
                    "application_error_status_codes values must be "
                    "HTTP error status codes"
                )
                raise TypeError(msg)

    @staticmethod
    def _group_errors_by_status_code(
        error_types: tuple[type[AppError], ...],
        status_codes: Mapping[type[AppError], int],
    ) -> dict[int, tuple[type[AppError], ...]]:
        grouped_errors: dict[int, list[type[AppError]]] = {}
        for error_type in error_types:
            if error_type not in status_codes:
                msg = (
                    f"{error_type.__name__} is declared by raises() but is not "
                    "registered in application_error_status_codes"
                )
                raise TypeError(msg)
            grouped_errors.setdefault(status_codes[error_type], []).append(error_type)

        return {
            status_code: tuple(grouped_error_types)
            for status_code, grouped_error_types in grouped_errors.items()
        }

    @staticmethod
    def _add_application_error_responses(
        responses: dict[int | str, dict[str, object]],
        errors_by_status_code: Mapping[int, tuple[type[AppError], ...]],
    ) -> None:
        for status_code, error_types in errors_by_status_code.items():
            response_key: int | str = (
                str(status_code) if str(status_code) in responses else status_code
            )
            response = dict(responses.get(response_key, {}))
            content = response.get("content")
            json_content = (
                content.get("application/json") if isinstance(content, dict) else None
            )
            if "model" in response or (
                isinstance(json_content, dict) and "schema" in json_content
            ):
                msg = (
                    f"Response {status_code} already defines a model or an "
                    "application/json schema"
                )
                raise TypeError(msg)

            response["model"] = _create_status_response_model(
                error_types,
                status_code,
            )
            response.setdefault(
                "description",
                _application_error_description(error_types),
            )
            responses[response_key] = response
