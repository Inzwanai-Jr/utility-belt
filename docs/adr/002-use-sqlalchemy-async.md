# ADR 002: Use SQLAlchemy 2.0 Async ORM

## Status
Accepted

## Context
We need a database ORM for the URL shortener that supports:
- Async database operations
- Type-safe queries with Pydantic integration
- Database migrations
- Support for SQLite (dev) and PostgreSQL (prod)
- UUID primary keys

## Decision
We will use **SQLAlchemy 2.0** with async support (asyncio + asyncpg/aiosqlite).

## Consequences
### Positive
- Modern 2.0 API with improved typing
- Full async support with `AsyncSession`
- Declarative models with `Mapped` type hints
- Alembic integration for migrations
- Works with both SQLite and PostgreSQL
- Flexible query building with `select()`

### Negative
- Learning curve for 2.0 API (different from 1.x)
- Async requires async drivers (aiosqlite, asyncpg)
- More verbose than synchronous ORMs

## Alternatives Considered
- **Tortoise ORM**: Simpler async ORM but less mature
- **Databases/encode**: Lower-level, more manual
- **Prisma (via Python client)**: Good but adds Node.js dependency
- **SQLAlchemy 1.x**: Legacy, no native async