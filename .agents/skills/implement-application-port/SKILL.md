---
name: implement-application-port
description: Implement or change an application service port, infrastructure adapter, and dependency-injection registration. Use for repositories, external services, cryptography, tokens, or other use-case dependencies.
---

# Implement an Application Port

1. Read [Application layer](../../../docs/rules/architecture/application-layer.md),
   [Infrastructure layer](../../../docs/rules/architecture/infrastructure-layer.md),
   and [Dependency boundaries](../../../docs/rules/architecture/dependency-boundaries.md)
   completely.
2. Inspect the consuming use case, existing port, adjacent adapters, the
   feature's DI registration, and `setup.di.ioc`.
3. Define or refine the application interface around the use case's needs.
4. Implement the interface in the same feature's infrastructure adapters.
5. If the implementation persists SQLAlchemy models, read
   [Database persistence](../../../docs/rules/architecture/database-persistence.md)
   completely and apply every model, converter, DAO, repository, transaction,
   model-registration, and scope rule that is relevant.
6. Register the interface and implementation wherever the dependency rules
   require it. Register database DAOs with the required scope.
7. Trace the dependency from handler to port to adapter to DI resolution. Finish
   when no application code knows the concrete implementation and every
   persistence component, when present, owns only its permitted responsibility.

