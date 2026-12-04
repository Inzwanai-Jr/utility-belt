# URL Shortener - Technology Stack

## Core Framework
| Component | Version | Purpose |
|-----------|---------|---------|
| **FastAPI** | 0.115+ | Async web framework with OpenAPI |
| **Starlette** | 0.41+ | ASGI framework (FastAPI foundation) |
| **Uvicorn** | 0.34+ | ASGI server for production |
| **Pydantic** | 2.10+ | Data validation & serialization |
| **Pydantic Settings** | 2.7+ | Configuration management |

## Database
| Component | Version | Purpose |
|-----------|---------|---------|
| **SQLAlchemy** | 2.0+ | Async ORM with declarative models |
| **AsyncPG** | 0.30+ | Async PostgreSQL driver |
| **aiosqlite** | 0.21+ | Async SQLite driver (dev) |
| **Alembic** | 1.14+ | Database migrations |
| **greenlet** | 3.1+ | Required for SQLAlchemy async |

## Utilities
| Component | Version | Purpose |
|-----------|---------|---------|
| **nanoid** | 2.0+ | URL-safe short code generation |
| **python-dotenv** | 1.0+ | Environment variable loading |
| **httpx** | 0.28+ | Async HTTP client (testing) |

## Testing
| Component | Version | Purpose |
|-----------|---------|---------|
| **pytest** | 9.0+ | Test framework |
| **pytest-asyncio** | 0.25+ | Async test support |
| **pytest-cov** | 6.0+ | Coverage reporting |

## Development & Deployment
| Component | Version | Purpose |
|-----------|---------|---------|
| **Docker** | 27+ | Containerization |
| **Docker Compose** | 2.30+ | Multi-container orchestration |
| **uv** | 0.5+ | Fast Python package manager |

## Development Dependencies
| Component | Version | Purpose |
|-----------|---------|---------|
| **ruff** | 0.9+ | Fast Python linter/formatter |
| **mypy** | 1.14+ | Static type checking |
| **pre-commit** | 4.0+ | Git hook framework |

## Architecture Decisions

### Async-First Design
All database operations, HTTP requests, and background tasks use async/await for maximum concurrency with minimal resource usage.

### Type Safety
- Pydantic v2 for runtime validation
- SQLAlchemy 2.0 with `Mapped` type hints
- mypy for static type checking
- Full type annotations in all code

### Configuration
- Pydantic Settings for type-safe config
- Environment variables with `.env` support
- Separate settings for test/prod via fixtures

### Database
- UUID primary keys for all tables
- Timezone-aware timestamps (UTC)
- Proper indexes for query performance
- Soft deletes (is_active flag)
- Cascade deletes for analytics

### API Design
- RESTful endpoints with proper HTTP codes
- OpenAPI 3.1 auto-generated docs
- Request/response models with examples
- Consistent error responses

### Testing Strategy
- Async tests with pytest-asyncio
- httpx.AsyncClient for API testing
- Database fixtures with transaction rollback
- 18 tests covering all endpoints

## Dependency Graph
```
pyproject.toml
├── fastapi
│   ├── starlette
│   ├── pydantic
│   └── uvicorn
├── sqlalchemy[asyncio]
│   ├── asyncpg (prod)
│   ├── aiosqlite (dev)
│   └── greenlet
├── alembic
├── nanoid
├── python-dotenv
├── httpx
└── dev dependencies
    ├── pytest, pytest-asyncio, pytest-cov
    ├── ruff, mypy, pre-commit
    └── uv
```

## Version Pinning Strategy
- Core dependencies: Pinned to major version (`>=2.0,<3.0`)
- Dev dependencies: Pinned to latest compatible
- Lock file: `uv.lock` for reproducible builds

## Security Considerations
- No hardcoded secrets (all in `.env`)
- SQL injection prevention via ORM
- XSS prevention via Jinja2 auto-escaping
- Rate limiting on write endpoints
- HTTPS-only in production (reverse proxy)