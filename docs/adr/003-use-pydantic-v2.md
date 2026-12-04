# ADR 003: Use Pydantic v2 for Validation

## Status
Accepted

## Context
We need request/response validation and serialization for the API. Requirements:
- Type-safe validation with Python type hints
- Fast performance
- OpenAPI schema generation
- Custom validators for URL and alias formats

## Decision
We will use **Pydantic v2** for all schema definitions.

## Consequences
### Positive
- Rust-based core (pydantic-core) for high performance
- Native integration with FastAPI
- Automatic OpenAPI schema generation
- Powerful validation with `field_validator` and `model_validator`
- Support for `HttpUrl`, `EmailStr`, custom types
- JSON schema generation

### Negative
- Breaking changes from v1 (migration needed if upgrading)
- Some edge cases with forward references
- Custom validators can be verbose

## Alternatives Considered
- **Marshmallow**: Good but slower, less type-safe
- **attrs/cattrs**: More manual work for validation
- **dataclasses + manual validation**: Too verbose