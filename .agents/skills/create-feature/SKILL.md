---
name: create-feature
description: Create a new regular or shared business feature with the project structure and dependency-registration seam. Use when adding or scaffolding a feature directory.
---

# Create a Feature

1. Read [Feature structure](../../../docs/rules/architecture/feature-structure.md)
   and [Dependency boundaries](../../../docs/rules/architecture/dependency-boundaries.md)
   completely.
2. Inspect adjacent features and project setup code to locate the feature roots
   and existing registration conventions.
3. Classify the feature as regular or shared. Default to a regular feature. Use
   `shared/features` only when the developer explicitly chooses a shared
   capability.
4. Create the three-layer package structure required by the feature-structure
   rules. Add the DI registration seam required for regular features.
5. Connect the feature to `setup.di.ioc` when required by the dependency rules.
6. Leave business DTOs, ports, adapters, and use cases to the task that needs
   them.
7. Inspect every created path against both canonical documents. Finish when the
   feature skeleton has no speculative business components and every required
   registration seam is reachable.

