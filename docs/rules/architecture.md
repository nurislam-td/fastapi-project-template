# Project Architecture Rules

## Feature Definition

- A feature represents a business capability and must be identified by its directory name, for example `auth` or `user`.
- Organize each feature into three layers: `api`, `application`, and `infrastructure`.

## Feature Structure

Use the following structure for every feature:

```text
<feature>/
├── api/
│   ├── <version>/                 # For example, v1
│   │   ├── schemas/               # Pydantic schemas
│   │   ├── router.py              # FastAPI APIRouter and endpoint registration
│   │   └── converters/            # Pydantic schemas -> application DTOs
│   └── depends/                   # Shared FastAPI dependencies
├── application/
│   ├── converters/                # Conversion of DTOs imported from shared features
│   ├── dto/                       # Application DTOs
│   ├── ports/                     # Service interfaces
│   └── use_cases/                 # Use cases
└── infrastructure/
    ├── adapters/                   # Implementations of application ports
    ├── dao/                        # Table-specific data access objects
    ├── models/                     # SQLAlchemy models
    ├── converters/                 # Between Infrastructure models and application DTOs
    └── di/
        └── register.py             # Interface-to-implementation registration
```

### API Layer

- Put every API version in its own directory, for example `api/v1`.
- Put Pydantic request and response schemas in `api/<version>/schemas`.
- Define the FastAPI `APIRouter` and register endpoints in `api/<version>/router.py`.
- Put conversions from Pydantic schemas to `application.dto` objects in `api/<version>/converters`.
- Do not create output schemas that duplicate application DTOs. Return application DTOs directly.
- Put reusable FastAPI `Depends` providers in `api/depends`. These are normally guards, request-parameter dependencies, and utility dependencies that are specific to FastAPI.

### Application Layer

- Put DTOs in `application/dto`.
- Put service interfaces in `application/ports`.
- Put use cases in `application/use_cases`.
- Use `application/converters` only when a DTO imported from a shared feature must be converted into the current feature's DTO.
- Name cross-feature DTO converter files `<source_feature>_<target_feature>.py`. For example, a converter from an `auth` DTO to a `user` DTO must be named `auth_user.py`.

#### Use Case Rules

- Implement each use case as a handler in its own file under `application/use_cases`.
- Every use case handler must inherit from `IHandler`.
- Do not divide use cases into commands and queries. Treat each application action as a use case regardless of whether it reads or changes state.
- Name each use case file after the action it performs, using a specific action-oriented name such as `create_incident.py`, `get_incident.py`, or `close_incident.py`.
- Avoid generic or grouping-oriented use case filenames such as `incidents.py`, `commands.py`, `queries.py`, or `manage.py`.

### Infrastructure Layer

- Put concrete implementations of application ports in `infrastructure/adapters`.
- Put data access objects in `infrastructure/dao`.
- Put SQLAlchemy models in `infrastructure/models`.
- Register SQLAlchemy models centrally in `setup.db.models`.
- Put conversions from infrastructure models to `application.dto` (or dto to models) objects in `infrastructure/converters`.
- Register concrete implementations against their interfaces in `infrastructure/di/register.py`.

#### Infrastructure Converter Rules

- Separate converters by direction:
  - `infrastructure/converters/dto_to_model`
  - `infrastructure/converters/model_to_dto`

#### DAO Rules

- Create a separate DAO for each SQLAlchemy model and its database table.
- A DAO may execute queries and persist models only for its own table.
- Repository adapters implement application ports and coordinate one or more DAOs.
- The application layer, including use cases and ports, must not import or depend on DAOs.
- DAOs must not call `commit` or `rollback`. Transaction boundaries belong to use cases through the unit of work.
- Register DAOs in the feature's `infrastructure/di/register.py` with request scope.

## Import Rules

1. Code in the `application` layer must not import from the `api` or `infrastructure` layers.
2. A feature must not import from another feature.
3. The only exception to the cross-feature import rule is an import from a feature located under `shared`.
4. Even for shared features, a feature's `application` layer may import only:
   - ports, normally from code in `application/use_cases`;
   - DTOs, and only from code in `application/converters`.
5. Modules in `shared.contrib.utils` may be imported freely by layers other than `application`. The `application` layer may import only application-specific utilities from `shared.contrib.application`.
6. `contrib` is the common location for shared foundations such as base classes and other reusable building blocks.
7. Whenever possible, code in the `api` and `infrastructure` layers must import shared code only from the corresponding layer of a shared feature:
   - `api` imports from shared `api`;
   - `infrastructure` imports from shared `infrastructure`.
8. If following the same-layer import rule is not practical, ask the developer for permission or architectural guidance before introducing the import.

## Dependency Inversion Rules

1. Every use case must depend on an interface for each service it requires, rather than on a concrete implementation.
2. Every service interface must be defined in the feature's `application/ports` directory.
3. Every service interface must have a corresponding implementation in the same feature's `infrastructure/adapters` directory.
4. For every feature outside `shared`, register each service interface and its concrete implementation in:

   ```python
   def register_dependencies(container: Container) -> None: ...
   ```

   Define this function in `features/<feature>/infrastructure/di/register.py`.
5. Invoke every feature's `register_dependencies` function from `setup.di.ioc`.

## Application Error Rules

### Application Error Definition

- Represent every expected application-layer failure with a concrete class that inherits from `AppError`.
- Put feature-specific application errors in `features/<feature>/application/exceptions.py`.
- Application errors must not import FastAPI types, HTTP status codes, or code from the `api` or `infrastructure` layers.
- Every concrete `AppError` must declare its own stable reason code in the following form:

  ```python
  reason_code: ClassVar[Literal["SOME_REASON"]] = "SOME_REASON"
  ```

- The `Literal` must contain exactly one string, and the assigned class value must match it.
- Every concrete `AppError` instance must expose `message` as a string. Additional fields may carry the application context required to construct that message.

### HTTP Status Mapping

- Put a feature's application-error-to-HTTP-status mapping in `features/<feature>/api/error_status_codes.py`.
- Type the mapping as `ApplicationErrorStatusCodes`.
- Mapping keys must be concrete `AppError` classes, and mapping values must be HTTP error status codes.
- The feature mapping is the single source of HTTP statuses for both the application error handler and generated OpenAPI responses.
- Every application error declared by an endpoint must be present in its feature mapping.

### Feature Route Class

- Each feature that exposes application errors through HTTP must define an explicit subclass of `APIRouteWithApplicationError` in its API layer.
- The subclass must provide the feature mapping through `application_error_status_codes`:

  ```python
  class IncidentAPIRoute(APIRouteWithApplicationError):
      application_error_status_codes = APPLICATION_ERROR_STATUS_CODES
  ```

- Do not configure `APIRouteWithApplicationError` through `partial`, a route-class factory, or direct use of the base class.
- Pass the configured route class to the `APIRouter` on which path operations are registered:

  ```python
  router = APIRouter(route_class=IncidentAPIRoute)
  ```

### Endpoint Error Declarations

- Declare every expected `AppError` that can leave an endpoint's use case with `@raises(...)`.
- Include errors raised by the use case and by ports invoked through that use case.
- Do not declare unexpected technical exceptions with `@raises(...)`.
- Place `@raises(...)` directly below the FastAPI path-operation decorator and above decorators that wrap the endpoint:

  ```python
  @router.post("/{incident_id}/assign")
  @raises(
      IncidentNotFoundError,
      InvalidIncidentAssignmentError,
      InvalidIncidentTransitionError,
  )
  @resolver_context.inject(scope=Scope.REQUEST)
  async def assign_incident(...) -> IncidentDTO:
      ...
  ```

- Update the endpoint declaration whenever the set of application errors reachable from its use case changes.
- Do not add an empty `@raises()` to endpoints that have no expected application errors.

### OpenAPI Response Generation

- Do not create or maintain manual response schemas for application errors.
- `APIRouteWithApplicationError` owns conversion of declared application errors into OpenAPI response models.
- Application errors that share an HTTP status must be represented as alternatives discriminated by `reason_code`.
- A generated application error response may be supplemented with descriptions, examples, headers, or additional media types.
- Do not manually define a response model or an `application/json` schema for a status generated from `@raises(...)`.
