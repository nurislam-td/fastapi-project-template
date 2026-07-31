---
name: implement-use-case
description: Coordinate a vertical business action across application, API, ports, infrastructure, dependency injection, and expected errors. Use when implementing a complete use case or endpoint behavior that crosses layers.
---

# Implement a Use Case

1. Read the [architecture index](../../../docs/rules/architecture.md) completely.
2. Inspect the target feature and express the requested action as one use case.
   Identify which of these parts are required: application handler and DTOs, API
   operation, service ports and adapters, database persistence, and expected
   application errors.
3. Apply `$add-application-use-case` for the application action.
4. Apply `$implement-application-port` for every required service dependency.
5. Apply `$expose-application-error` for expected failures that cross the HTTP
   boundary.
6. Apply `$add-api-operation` when the use case is exposed through FastAPI.
7. When the use case consumes a shared feature, read
   [Dependency boundaries](../../../docs/rules/architecture/dependency-boundaries.md)
   before introducing any cross-feature import.
8. Review the completed vertical slice against every canonical document selected
   by the narrower skills. Finish when every requested behavior belongs to the
   correct layer and every cross-layer dependency follows an allowed direction.

