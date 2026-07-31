---
name: add-api-operation
description: Add or change a versioned FastAPI operation, request schema, API converter, route, or FastAPI dependency. Use when work touches a feature's API layer.
---

# Add an API Operation

1. Read [API layer](../../../docs/rules/architecture/api-layer.md) and
   [Dependency boundaries](../../../docs/rules/architecture/dependency-boundaries.md)
   completely.
2. Inspect the target feature's current API version, router, schemas, converters,
   and dependencies.
3. Add only the API-boundary components required by the operation: input schema,
   schema-to-DTO converter, endpoint registration, and FastAPI-specific
   dependencies.
4. Return application DTOs directly where the API-layer rules require it.
5. When expected application errors can cross the endpoint, apply
   `$expose-application-error` before finalizing the route.
6. Inspect every changed API import and every shared dependency against the
   dependency rules. Finish when the operation translates the transport boundary
   without absorbing application or infrastructure responsibilities.

