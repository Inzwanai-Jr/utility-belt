# ADR 007: Use pytest + httpx for Testing

## Status
Accepted

## Context
We need a testing framework that supports:
- Async testing
- FastAPI TestClient integration
- Database fixtures with transaction rollback
- Clear test organization

## Decision
We will use **pytest** with **pytest-asyncio** and **httpx.AsyncClient** for testing.

## Consequences
### Positive
- Native async support with pytest-asyncio
- httpx.AsyncClient works seamlessly with FastAPI
- Powerful fixture system for test setup
- Transaction rollback fixtures for database isolation
- Rich ecosystem of plugins

### Negative
- Learning curve for async fixtures
- Need to manage event loop scope

## Alternatives Considered
- **unittest**: Verbose, less pytest integration
- **FastAPI TestClient (sync)**: Doesn't test async code paths
- **pytest with sync client**: Misses async issues