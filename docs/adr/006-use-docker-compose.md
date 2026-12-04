# ADR 006: Use Docker Compose for Local Development

## Status
Accepted

## Context
We need a consistent development environment that:
- Runs PostgreSQL database
- Runs the FastAPI application
- Supports hot-reload for development
- Matches production environment

## Decision
We will use **Docker Compose** for local development with multi-stage Dockerfile.

## Consequences
### Positive
- Consistent environment across team members
- Easy PostgreSQL setup with health checks
- Multi-stage build for smaller production images
- Volume mounting for hot-reload
- Production-like environment locally

### Negative
- Requires Docker installation
- Slightly slower than native on macOS/Windows
- Need to manage container lifecycle

## Alternatives Considered
- **Native PostgreSQL + venv**: Inconsistent across machines
- **Podman**: Similar but less common
- **SQLite only**: Not production-like