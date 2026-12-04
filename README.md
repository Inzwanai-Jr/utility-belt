# URL Shortener

A modern, production-ready URL shortener built with FastAPI, SQLAlchemy 2.0, and Pydantic v2.

## Features

- **Short URL Creation**: Create short URLs with optional custom aliases
- **Redirect**: Fast redirects with click tracking
- **Analytics**: Track clicks with detailed statistics (total, daily, weekly, monthly)
- **Expiration**: Set expiration dates for short URLs
- **Rate Limiting**: Built-in rate limiting to prevent abuse
- **Modern Stack**: FastAPI, SQLAlchemy 2.0 (async), Pydantic v2, nanoid
- **Database Agnostic**: Works with SQLite (dev) and PostgreSQL (prod)
- **Migrations**: Alembic for database migrations
- **Testing**: Comprehensive test suite with pytest
- **Containerization**: Docker support for easy deployment

## Quick Start

### Prerequisites

- Python 3.11+
- uv (recommended) or pip

### Installation

```bash
# Clone the repository
cd url_shortener

# Install dependencies using uv (recommended)
uv pip install -e ".[dev]"

# Or using pip
pip install -e ".[dev]"

# Copy environment configuration
cp .env.example .env

# Run database migrations
alembic upgrade head

# Start the development server
uvicorn app.main:app --reload
```

The API will be available at:
- **API**: http://localhost:8000
- **Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

## API Endpoints

### Create Short URL
```bash
POST /api/shorten
Content-Type: application/json

{
  "original_url": "https://example.com/very/long/url/path",
  "custom_alias": "my-link",  # optional
  "expires_in_days": 30       # optional
}
```

Response:
```json
{
  "id": "uuid",
  "short_code": "abc123",
  "short_url": "http://localhost:8000/abc123",
  "original_url": "https://example.com/very/long/url/path",
  "custom_alias": "my-link",
  "click_count": 0,
  "expires_at": "2024-12-03T12:00:00Z",
  "is_active": true,
  "created_at": "2024-11-03T12:00:00Z"
}
```

### Redirect to Original URL
```bash
GET /{short_code}
```
Returns a 307 redirect to the original URL.

### Get URL Statistics
```bash
GET /api/stats/{short_code}
```

Response:
```json
{
  "id": "uuid",
  "short_code": "abc123",
  "short_url": "http://localhost:8000/abc123",
  "original_url": "https://example.com/very/long/url/path",
  "custom_alias": "my-link",
  "total_clicks": 42,
  "clicks_today": 5,
  "clicks_this_week": 15,
  "clicks_this_month": 30,
  "expires_at": "2024-12-03T12:00:00Z",
  "is_active": true,
  "created_at": "2024-11-03T12:00:00Z",
  "recent_clicks": [
    {
      "ip_address": "192.168.1.1",
      "user_agent": "Mozilla/5.0...",
      "referer": "https://google.com",
      "country": "US",
      "clicked_at": "2024-11-03T12:30:00Z"
    }
  ]
}
```

### Delete Short URL
```bash
DELETE /api/{short_code}
```
Returns 204 No Content.

### List All Short URLs
```bash
GET /api/?page=1&page_size=20
```

Response:
```json
{
  "items": [...],
  "total": 100,
  "page": 1,
  "page_size": 20,
  "total_pages": 5
}
```

## Configuration

Environment variables (see `.env.example`):

| Variable | Default | Description |
|----------|---------|-------------|
| `APP_NAME` | URL Shortener | Application name |
| `DEBUG` | false | Enable debug mode |
| `HOST` | 0.0.0.0 | Server host |
| `PORT` | 8000 | Server port |
| `DATABASE_URL` | sqlite+aiosqlite:///./url_shortener.db | Database connection URL |
| `SHORT_CODE_LENGTH` | 8 | Length of generated short codes |
| `SHORT_CODE_ALPHABET` | alphanumeric | Characters for short codes |
| `BASE_URL` | http://localhost:8000 | Base URL for generated links |
| `RATE_LIMIT` | 60 | Requests per minute per IP |

### Database

For production, use PostgreSQL:

```bash
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/url_shortener
```

Install PostgreSQL dependencies:
```bash
uv pip install -e ".[postgres]"
```

## Development

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_urls.py
```

### Code Quality

```bash
# Format code
black app tests

# Lint
ruff check app tests

# Type check
mypy app
```

### Database Migrations

```bash
# Create a new migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback one migration
alembic downgrade -1
```

## Docker

### Build and Run

```bash
# Build image
docker build -t url-shortener .

# Run container
docker run -p 8000:8000 --env-file .env url-shortener
```

### Docker Compose

```bash
# Start all services (app + postgres)
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## Project Structure

```
url_shortener/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI app factory
│   ├── config.py            # Configuration management
│   ├── database.py          # Database connection
│   ├── dependencies.py      # FastAPI dependencies
│   ├── models/
│   │   ├── __init__.py
│   │   ├── base.py          # Base model mixins
│   │   └── url.py           # URL & Click models
│   ├── schemas/
│   │   ├── __init__.py
│   │   └── url.py           # Pydantic schemas
│   ├── api/
│   │   ├── __init__.py
│   │   └── urls.py          # URL API routes
│   └── core/
│       ├── __init__.py
│       └── short_code.py    # Short code generation
├── alembic/
│   ├── env.py               # Alembic environment
│   ├── script.py.mako       # Migration template
│   └── versions/            # Migration files
├── tests/
│   ├── __init__.py
│   ├── conftest.py          # Pytest fixtures
│   └── test_urls.py         # API tests
├── .env.example             # Environment template
├── alembic.ini              # Alembic config
├── pyproject.toml           # Project config
├── Dockerfile               # Docker image
├── docker-compose.yml       # Docker services
└── README.md
```

## Production Deployment

1. **Use PostgreSQL**: Set `DATABASE_URL` to PostgreSQL connection string
2. **Disable Debug**: Set `DEBUG=false`
3. **Use Reverse Proxy**: Run behind nginx/traefik with SSL
4. **Configure Rate Limiting**: Adjust `RATE_LIMIT` as needed
5. **Use Redis for Rate Limiting**: Replace in-memory limiter with Redis (TODO)
6. **Monitor**: Add logging, metrics, and health checks

## License

MIT License