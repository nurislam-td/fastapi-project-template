# API Layer

- Put every API version in its own directory, for example `api/v1`.
- Put Pydantic request and response schemas in `api/<version>/schemas`.
- Define the FastAPI `APIRouter` and register endpoints in
  `api/<version>/router.py`.
- Put conversions from Pydantic schemas to `application.dto` objects in
  `api/<version>/converters`.
- Return application DTOs directly instead of creating output schemas that
  duplicate them.
- Put reusable FastAPI `Depends` providers in `api/depends`. These are normally
  guards, request-parameter dependencies, and utility dependencies specific to
  FastAPI.

