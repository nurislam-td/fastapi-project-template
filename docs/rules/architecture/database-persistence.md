# Database Persistence

## Models and converters

- Put SQLAlchemy models in `infrastructure/models`.
- Register SQLAlchemy models centrally in `setup.db.models`.
- Put conversions between infrastructure models and `application.dto` objects
  in `infrastructure/converters`.
- Separate converters by direction:
  - `infrastructure/converters/dto_to_model`
  - `infrastructure/converters/model_to_dto`

## DAOs and repositories

- Put data access objects in `infrastructure/dao`.
- Create a separate DAO for each SQLAlchemy model and its database table.
- Let a DAO execute queries and persist models only for its own table.
- Implement application repository ports with repository adapters that
  coordinate one or more DAOs.
- Keep DAOs out of the application layer, including use cases and ports.
- Keep transaction completion out of DAOs. Transaction boundaries belong to use
  cases through the unit of work; DAOs do not call `commit` or `rollback`.
- Register DAOs in the feature's `infrastructure/di/register.py` with request
  scope.

