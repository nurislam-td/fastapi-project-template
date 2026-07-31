---
name: add-application-use-case
description: Add or change an application action, handler, DTO, application converter, or service port. Use when implementing business orchestration inside a feature's application layer.
---

# Add an Application Use Case

1. Read [Application layer](../../../docs/rules/architecture/application-layer.md)
   and [Dependency boundaries](../../../docs/rules/architecture/dependency-boundaries.md)
   completely.
2. Inspect nearby handlers, DTOs, converters, ports, and the shared application
   foundations used by the feature.
3. Define the action as one handler in one action-named file and make it inherit
   from `IHandler`.
4. Add only the DTOs and shared-feature converters needed by that action.
5. Express every required service as an application port. Keep concrete service,
   transport, and persistence details outside the application layer.
6. Apply `$implement-application-port` for ports that need a new or changed
   implementation.
7. Inspect every application import against the dependency rules. Finish when
   the handler expresses the requested action entirely in application terms and
   all required services are represented by ports.

