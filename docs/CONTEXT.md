# URL Shortener - Project Context

## Overview
A modern, production-ready URL shortener API built with FastAPI. Provides URL shortening with custom aliases, expiration, click analytics, and a responsive landing page.

## Project Goals
- Fast, reliable URL shortening service
- Clean REST API with OpenAPI documentation
- Click tracking with IP, user agent, referer analytics
- Production-ready with Docker, migrations, tests
- Extensible architecture for future features

## Key Features
1. **URL Shortening**: Create short codes (8 chars) or custom aliases
2. **Expiration**: Optional TTL for links (days)
3. **Analytics**: Click counting, recent clicks with metadata
4. **Redirects**: 307 redirects with analytics tracking
5. **Soft Delete**: Deactivate URLs without data loss
6. **Landing Page**: Modern UI for manual URL shortening
7. **Rate Limiting**: In-memory rate limiter (configurable)
8. **Health Checks**: Kubernetes-ready `/health` endpoint

## Architecture
```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Client    │────▶│  FastAPI    │────▶│  PostgreSQL │
│  (Browser/  │     │   (Async)   │     │  (AsyncPG)  │
│   API)      │     │             │     │             │
└─────────────┘     └─────────────┘     └─────────────┘
                           │
                           ▼
                    ┌─────────────┐
                    │   Alembic   │
                    │  Migrations │
                    └─────────────┘
```

## Data Model
### URLMapping
- `id`: UUID (primary key)
- `short_code`: String(20), unique, indexed
- `original_url`: Text, not null
- `custom_alias`: String(50), unique, nullable
- `click_count`: Integer, default 0
- `expires_at`: DateTime(timezone=True), nullable
- `is_active`: Boolean, default True
- `created_at`: DateTime(timezone=True), auto
- `updated_at`: DateTime(timezone=True), auto

### ClickAnalytics
- `id`: UUID (primary key)
- `url_mapping_id`: UUID, FK to URLMapping (CASCADE)
- `ip_address`: String(45), nullable
- `user_agent`: Text, nullable
- `referer`: Text, nullable
- `country`: String(2), nullable
- `created_at`: DateTime(timezone=True), auto

## API Endpoints
| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/shorten` | Create short URL |
| GET | `/s/{short_code}` | Redirect to original |
| GET | `/api/stats/{short_code}` | Get click analytics |
| DELETE | `/api/{short_code}` | Deactivate URL |
| GET | `/api/` | List all URLs (paginated) |
| GET | `/health` | Health check |
| GET | `/` | Landing page |

> **Note**: The redirect route uses `/s/{short_code}` prefix to avoid conflicts with future tool routes (e.g., `/tools/youtube-transcript`). This keeps the root namespace free for application routes.

## Configuration
Environment variables (`.env`):
- `DATABASE_URL`: PostgreSQL connection string
- `BASE_URL`: Base URL for short links (default: http://localhost:8000)
- `DEBUG`: Enable debug mode (default: false)
- `HOST`: Server host (default: 0.0.0.0)
- `PORT`: Server port (default: 8000)
- `RATE_LIMIT_REQUESTS`: Requests per window (default: 100)
- `RATE_LIMIT_WINDOW`: Window in seconds (default: 60)

## Development Setup
```bash
# With Docker
docker-compose up -d

# Local (requires PostgreSQL)
cp .env.example .env
# Edit .env with your DATABASE_URL
.venv/bin/uvicorn app.main:app --reload
```

## Testing
```bash
.venv/bin/pytest tests/ -v
```

## Deployment
```bash
# Build production image
docker build -t url-shortener .

# Run with Docker Compose (production)
docker-compose -f docker-compose.yml up -d
```

## Extension Points
1. **Authentication**: Add JWT/OAuth to dependencies
2. **Rate Limiting**: Replace in-memory with Redis
3. **GeoIP**: Add MaxMind integration for country detection
4. **Caching**: Add Redis for URL lookup caching
5. **Metrics**: Add Prometheus metrics endpoint
6. **Admin UI**: Build admin dashboard for link management
7. **QR Codes**: Generate QR codes for short URLs
8. **Bulk Operations**: Batch create/import URLs