---
name: expose-application-error
description: Define or expose an expected application failure through FastAPI and OpenAPI. Use when adding AppError classes, reason codes, HTTP mappings, route classes, or endpoint raises declarations.
---

# Expose an Application Error

1. Read [Application errors](../../../docs/rules/architecture/application-errors.md)
   completely.
2. Trace every expected failure reachable from the endpoint's use case,
   including failures raised by invoked ports. Separate expected application
   failures from unexpected technical exceptions.
3. Define each required concrete `AppError` in the application layer with its
   stable reason code, message, and necessary context.
4. Add every exposed error to the feature's typed HTTP status mapping.
5. Configure the feature's explicit route subclass and its router as required by
   the canonical rules.
6. Declare the reachable errors on each affected endpoint with `@raises(...)` in
   the required decorator position.
7. Inspect generated-response configuration for manual schemas that conflict
   with the route-generated application error response.
8. Finish when each expected failure has one stable reason code, one mapped HTTP
   status, and an accurate declaration on every endpoint from which it can
   escape.

