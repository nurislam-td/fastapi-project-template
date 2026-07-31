# Feature Structure

## Feature definition

- A feature represents a business capability and is identified by its directory
  name, for example `auth` or `user`.
- Organize each feature into three layers: `api`, `application`, and
  `infrastructure`.

## Directory structure

Use the following structure for every feature:

```text
<feature>/
├── api/
│   ├── <version>/                 # For example, v1
│   │   ├── schemas/               # Pydantic schemas
│   │   ├── router.py              # FastAPI APIRouter and endpoint registration
│   │   └── converters/            # Pydantic schemas -> application DTOs
│   └── depends/                   # Shared FastAPI dependencies
├── application/
│   ├── converters/                # Conversion of DTOs imported from shared features
│   ├── dto/                       # Application DTOs
│   ├── ports/                     # Service interfaces
│   └── use_cases/                 # Use cases
└── infrastructure/
    ├── adapters/                   # Implementations of application ports
    ├── dao/                        # Table-specific data access objects
    ├── models/                     # SQLAlchemy models
    ├── converters/                 # Between infrastructure models and application DTOs
    └── di/
        └── register.py             # Interface-to-implementation registration
```

