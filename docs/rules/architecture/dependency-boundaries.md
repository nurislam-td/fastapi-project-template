# Dependency Boundaries

## Imports

1. Code in the `application` layer imports neither `api` nor `infrastructure`.
2. A feature does not import from another feature unless the imported feature is
   located under `shared`.
3. When importing from a shared feature, application code may import only:
   - ports, normally from code in `application/use_cases`;
   - DTOs, only from code in `application/converters`.
4. Layers other than `application` may freely import `shared.contrib.utils`.
   Application code imports only application-specific utilities from
   `shared.contrib.application`.
5. Use `contrib` for shared foundations such as base classes and other reusable
   building blocks.
6. Whenever possible, API and infrastructure code import shared code from the
   corresponding layer of a shared feature:
   - `api` imports from shared `api`;
   - `infrastructure` imports from shared `infrastructure`.
7. API code may import a DTO directly from a shared feature's `application`
   layer only to annotate a parameter whose value is provided by a FastAPI
   `Depends` imported from that same shared feature's `api` layer. The
   dependency must explicitly declare that exact DTO as its return type. This
   exception applies only to the dependency parameter annotation; it does not
   permit using the DTO as an unrelated endpoint response type.
8. When the same-layer import rule is impractical, ask the developer for
   permission or architectural guidance before introducing the import.

## Dependency inversion

1. Every use case depends on an interface for each required service instead of a
   concrete implementation.
2. Define every service interface in the feature's `application/ports`
   directory.
3. Provide a corresponding implementation for every service interface in the
   same feature's `infrastructure/adapters` directory.
4. For every feature outside `shared`, register each service interface and its
   concrete implementation in:

   ```python
   def register_dependencies(container: Container) -> None: ...
   ```

   Define the function in
   `features/<feature>/infrastructure/di/register.py`.
5. Invoke every feature's `register_dependencies` function from `setup.di.ioc`.
