# ADR 008: Project Structure - Modular FastAPI Layout

## Status
Accepted

## Context
We need a scalable project structure for the URL shortener that:
- Separates concerns (API, models, schemas, core, database)
- Follows FastAPI best practices
- Supports easy testing
- Allows for future growth

## Decision
We will use a **modular FastAPI layout** with the following structure:

```
app/
├── __init__.py
├── main.py              # App factory, lifespan, root routes
├── api/                 # API routes
│   ├── __init__.py
│   └── urls.py          # URL shortening endpoints
├── core/                # Core utilities
│   ├── __init__.py
│   └── short_code.py    # nanoid generation
├── database.py          # Database connection & session
├── dependencies.py      # FastAPI dependencies (IP, UA, rate limit)
├── models/              # SQLAlchemy models
│   ├── __init__.py
│   ├── base.py          # Base model & mixins
│   └── url.py           # URLMapping, ClickAnalytics
├── schemas/             # Pydantic schemas
│   ├── __init__.py
│   └── url.py           # Request/response models
├── config.py            # Settings management
└── templates/           # Jinja2 templates
    └── landing.html
```

## Consequences
### Positive
- Clear separation of concerns
- Easy to find related code
- Follows FastAPI community patterns
- Scales well as features are added
- Test-friendly structure

### Negative
- More files than a flat structure
- Circular import risk (managed with TYPE_CHECKING)

## Alternatives Considered
- **Flat structure**: All in one file - doesn't scale
- **Domain-driven**: Overkill for this size
- **Feature-based**: Good but more complex for simple app