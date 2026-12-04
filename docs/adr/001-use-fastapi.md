# ADR 001: Use FastAPI as Web Framework

## Status
Accepted

## Context
We need a modern, fast, and type-safe web framework for building a URL shortener API. The framework should support:
- Async/await for high concurrency
- Automatic OpenAPI documentation
- Request validation with Pydantic
- Dependency injection
- Easy testing

## Decision
We will use **FastAPI** as the web framework.

## Consequences
### Positive
- Excellent async support with Starlette foundation
- Automatic OpenAPI/Swagger UI generation
- Built-in Pydantic v2 validation
- Native dependency injection system
- High performance (on par with Node.js/Go)
- Great developer experience with type hints
- Strong community and ecosystem

### Negative
- Relatively newer than Flask/Django (but mature enough)
- Some advanced features require Starlette knowledge
- Smaller ecosystem than Django for admin/auth

## Alternatives Considered
- **Flask**: Simpler but no async, no built-in validation, manual OpenAPI
- **Django**: Full-featured but heavier, async support still maturing
- **Starlette**: Lower-level, more manual work needed
- **aiohttp**: Good async but more verbose, no built-in validation