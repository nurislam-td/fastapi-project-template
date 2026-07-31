# Infrastructure Layer

- Put concrete implementations of application ports in
  `infrastructure/adapters`.
- Register concrete implementations against their interfaces in
  `infrastructure/di/register.py`.

Database-specific infrastructure rules, including models, DAOs, repositories,
and model/DTO converters, are defined in
[Database persistence](database-persistence.md).

