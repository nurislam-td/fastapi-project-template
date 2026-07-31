## Architecture

Before creating or modifying production code:

1. Read the [architecture index](docs/rules/architecture.md).
2. Apply every task skill that matches the requested change.
3. Read and follow the canonical rule documents named by those skills.

## Task routing

| Task | Skill |
| --- | --- |
| Create a regular or shared feature | `create-feature` |
| Implement a vertical business action | `implement-use-case` |
| Add or change a FastAPI operation | `add-api-operation` |
| Add or change application DTOs, converters, ports, or a handler | `add-application-use-case` |
| Implement an application port or infrastructure adapter | `implement-application-port` |
| Expose an expected application failure through HTTP | `expose-application-error` |
| Review architecture compliance | `review-architecture` |

A vertical use case normally requires `implement-use-case` together with every
matching narrower skill.

The architecture rules are mandatory. The documents under
`docs/rules/architecture/` are their single source of truth. Skills define only
the workflow for applying those rules.
