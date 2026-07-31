---
name: review-architecture
description: Review code changes for compliance with the project's feature, layer, dependency, persistence, DI, and application-error rules. Use when auditing a diff, feature, branch, or architecture compliance without changing code.
---

# Review Architecture

1. Read the [architecture index](../../../docs/rules/architecture.md) completely.
2. Use the current working-tree diff as the default review scope, including
   staged and untracked files. Review an entire feature, branch, or other range
   only when the user explicitly requests that scope.
3. Classify the changed production files by architectural concern and read every
   canonical rule document relevant to those concerns.
4. Trace imports, use-case dependencies, port implementations, DI registrations,
   persistence ownership, transaction boundaries, and exposed application errors
   across changed seams. Inspect unchanged neighboring code when needed to verify
   a changed dependency or registration.
5. Report each violation with its location, violated canonical rule, consequence,
   and minimal correction. Order findings by impact. If there are no violations,
   state that explicitly and identify any areas the available diff could not
   prove.
6. Do not modify code during the review. Finish when every changed production
   file has been checked against every applicable rule document.

