# ADR 004: Use Alembic for Database Migrations

## Status
Accepted

## Context
We need a database migration tool that works with SQLAlchemy and supports:
- Version-controlled schema changes
- Upgrade/downgrade paths
- Async migration support
- Team collaboration

## Decision
We will use **Alembic** for database migrations.

## Consequences
### Positive
- Native SQLAlchemy integration
- Auto-generation from model changes
- Supports async migrations
- Version control friendly
- Rollback support

### Negative
- Requires manual review of auto-generated migrations
- Complex migrations need SQL knowledge
- Initial setup can be tricky

## Alternatives Considered
- **Manual SQL scripts**: No versioning, error-prone
- **Django migrations**: Django-specific
- **Liquibase**: Java-based, more complex