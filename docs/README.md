# URL Shortener - Documentation

## Table of Contents

### Architecture Decision Records (ADRs)
- [ADR 001: Use FastAPI as Web Framework](adr/001-use-fastapi.md)
- [ADR 002: Use SQLAlchemy 2.0 Async ORM](adr/002-use-sqlalchemy-async.md)
- [ADR 003: Use Pydantic v2 for Validation](adr/003-use-pydantic-v2.md)
- [ADR 004: Use Alembic for Database Migrations](adr/004-use-alembic.md)
- [ADR 005: Use nanoid for Short Code Generation](adr/005-use-nanoid.md)
- [ADR 006: Use Docker Compose for Local Development](adr/006-use-docker-compose.md)
- [ADR 007: Use pytest + httpx for Testing](adr/007-use-pytest-httpx.md)
- [ADR 008: Project Structure - Modular FastAPI Layout](adr/008-project-structure.md)

### Project Context
- [CONTEXT.md](CONTEXT.md) - Project overview, architecture, data model, API endpoints
- [STACK.md](STACK.md) - Complete technology stack with versions and rationale

### Graph Analysis
- [GRAPH_REPORT.md](../graphify-out/GRAPH_REPORT.md) - Knowledge graph analysis with community detection

## Quick Start

```bash
# Development
docker-compose up -d

# Run tests
.venv/bin/pytest tests/ -v

# View API docs
open http://localhost:8000/docs
```

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                      FastAPI Application                     │
├─────────────────────────────────────────────────────────────┤
│  app/main.py          → App factory, lifespan, routes       │
│  app/api/urls.py      → REST endpoints                      │
│  app/core/short_code.py → nanoid generation                 │
│  app/dependencies.py  → FastAPI dependencies                │
├─────────────────────────────────────────────────────────────┤
│  app/models/url.py    → SQLAlchemy models (URLMapping,      │
│                         ClickAnalytics)                      │
│  app/schemas/url.py   → Pydantic request/response models    │
│  app/database.py      → Async database connection           │
│  app/config.py        → Pydantic Settings                   │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
                    ┌─────────────────┐
                    │   PostgreSQL    │
                    │   (AsyncPG)     │
                    └─────────────────┘
                              │
                              ▼
                    ┌─────────────────┐
                    │    Alembic      │
                    │  Migrations     │
                    └─────────────────┘
```

## Key Components

| Component | File | Responsibility |
|-----------|------|----------------|
| **App Factory** | `app/main.py` | FastAPI creation, lifespan, root routes |
| **API Routes** | `app/api/urls.py` | All `/api/*` endpoints |
| **Redirect Route** | `app/main.py` | `/s/{short_code}` 307 redirect |
| **Short Codes** | `app/core/short_code.py` | nanoid generation + collision check |
| **Models** | `app/models/url.py` | URLMapping, ClickAnalytics |
| **Schemas** | `app/schemas/url.py` | Request/response validation |
| **Database** | `app/database.py` | Async engine, sessions, table creation |
| **Config** | `app/config.py` | Environment-based settings |
| **Dependencies** | `app/dependencies.py` | IP, UA, referer, rate limiting |

## Extension Points

See [CONTEXT.md#extension-points](CONTEXT.md#extension-points) for 8+ extension ideas including authentication, Redis caching, GeoIP, metrics, admin UI, QR codes, and bulk operations.

## Graph Analysis

The [GRAPH_REPORT.md](../graphify-out/GRAPH_REPORT.md) provides:
- 11 detected communities with cohesion scores
- 10 god nodes (highest connectivity)
- 5 surprising cross-community connections
- 10 suggested exploration questions
- Health check results
- Refactoring recommendations

Run `graphify query "<question>"` in the project root to explore the graph interactively.