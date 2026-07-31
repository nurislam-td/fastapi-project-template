# Application Errors

## Application error definition

- Represent every expected application-layer failure with a concrete class that
  inherits from `AppError`.
- Put feature-specific application errors in
  `features/<feature>/application/exceptions.py`.
- Keep FastAPI types, HTTP status codes, and code from the `api` and
  `infrastructure` layers out of application errors.
- Give every concrete `AppError` its own stable reason code:

  ```python
  reason_code: ClassVar[Literal["SOME_REASON"]] = "SOME_REASON"
  ```

- Put exactly one string in the `Literal` and assign that same string to the
  class value.
- Expose `message` as a string on every concrete `AppError` instance. Additional
  fields may carry the application context required to construct the message.

## HTTP status mapping

- Put a feature's application-error-to-HTTP-status mapping in
  `features/<feature>/api/error_status_codes.py`.
- Type the mapping as `ApplicationErrorStatusCodes`.
- Use concrete `AppError` classes as keys and HTTP error status codes as values.
- Treat the feature mapping as the single source of HTTP statuses for both the
  application error handler and generated OpenAPI responses.
- Include every application error declared by an endpoint in its feature
  mapping.

## Feature route class

- Define an explicit `APIRouteWithApplicationError` subclass in the API layer of
  every feature that exposes application errors through HTTP.
- Provide the feature mapping through `application_error_status_codes`:

  ```python
  class FeatureAPIRoute(APIRouteWithApplicationError):
      application_error_status_codes = APPLICATION_ERROR_STATUS_CODES
  ```

- Use the explicit subclass instead of configuring
  `APIRouteWithApplicationError` through `partial`, a route-class factory, or
  direct use of the base class.
- Pass the configured route class to the `APIRouter` that owns the path
  operations:

  ```python
  router = APIRouter(route_class=FeatureAPIRoute)
  ```

## Endpoint declarations

- Declare every expected `AppError` that can leave an endpoint's use case with
  `@raises(...)`, including errors raised by ports invoked through that use case.
- Keep unexpected technical exceptions out of `@raises(...)`.
- Place `@raises(...)` directly below the FastAPI path-operation decorator and
  above decorators that wrap the endpoint:

  ```python
  @router.post("/{resource_id}/actions")
  @raises(
      ResourceNotFoundError,
      InvalidResourceStateError,
  )
  @resolver_context.inject(scope=Scope.REQUEST)
  async def perform_resource_action(...) -> ResourceDTO:
      ...
  ```

- Update the endpoint declaration whenever the set of reachable application
  errors changes.
- Omit `@raises()` from endpoints with no expected application errors.

## OpenAPI responses

- Let `APIRouteWithApplicationError` convert declared application errors into
  OpenAPI response models. Do not maintain manual application error response
  schemas.
- Represent application errors that share an HTTP status as alternatives
  discriminated by `reason_code`.
- A generated application error response may be supplemented with descriptions,
  examples, headers, or additional media types.
- Do not manually define a response model or an `application/json` schema for a
  status generated from `@raises(...)`.

