# Application Layer

## Components

- Put DTOs in `application/dto`.
- Put service interfaces in `application/ports`.
- Put use cases in `application/use_cases`.
- Use `application/converters` only when a DTO imported from a shared feature
  must be converted into the current feature's DTO.
- Name a cross-feature DTO converter `<source_feature>_<target_feature>.py`. For
  example, name a converter from an `auth` DTO to a `user` DTO `auth_user.py`.

## Use cases

- Implement each use case as a handler in its own file under
  `application/use_cases`.
- Make every use case handler inherit from `IHandler`.
- Treat each application action as a use case regardless of whether it reads or
  changes state. Do not divide use cases into commands and queries.
- Name each use case file after its action using the
  `<action>_<business_object>.py` pattern.
- Avoid generic or grouping-oriented filenames such as `<feature>.py`,
  `commands.py`, `queries.py`, or `manage.py`.

