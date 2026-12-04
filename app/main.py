"""FastAPI application factory and main entry point."""

from contextlib import asynccontextmanager
from fastapi import Depends, FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import urls_router
from app.config import get_settings
from app.database import db, get_db
from app.dependencies import get_client_ip, get_referer, get_user_agent
from app.models.url import ClickAnalytics, URLMapping
from app.routers.tools.router import router as tools_router
from app.routers.tools.registry import active_tools
from app.templating import templates


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    settings = get_settings()
    await db.create_tables()
    yield
    # Shutdown
    await db.close()


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        description="A modern URL shortener API built with FastAPI",
        version="0.1.0",
        docs_url="/docs" if settings.debug else None,
        redoc_url="/redoc" if settings.debug else None,
        lifespan=lifespan,
    )

    # Static files
    app.mount("/static", StaticFiles(directory="static"), name="static")

    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include routers
    app.include_router(urls_router)
    app.include_router(tools_router)

    # Health check endpoint
    @app.get("/health", tags=["health"])
    async def health_check():
        return {"status": "healthy", "service": settings.app_name}

    # Landing page - show tools hub (Batman's Utility Belt)
    # Workaround for Jinja2 cache bug with Python 3.14: use templates.env.from_string to bypass cache
    @app.get("/", response_class=HTMLResponse, include_in_schema=False)
    async def landing_page(request: Request):
        with open("app/templates/tools/hub.html", "r") as f:
            hub_template = f.read()
        # Use the shared templates environment but compile from string to bypass cache
        template = templates.env.from_string(hub_template)
        rendered = template.render(request=request, tools=active_tools())
        return HTMLResponse(content=rendered)

    # Redirect route (under /s/ prefix to avoid conflicts with API/tools routes)
    @app.get(
        "/s/{short_code}",
        summary="Redirect to original URL",
        description="Redirect to the original URL. Tracks click analytics.",
        responses={
            307: {"description": "Redirect to original URL"},
            404: {"description": "Short URL not found"},
            410: {"description": "Short URL has expired"},
        },
    )
    async def redirect_to_original(
        short_code: str,
        request: Request,
        db: AsyncSession = Depends(get_db),
        client_ip: str = Depends(get_client_ip),
        user_agent: str | None = Depends(get_user_agent),
        referer: str | None = Depends(get_referer),
    ) -> RedirectResponse:
        """Redirect to the original URL and track click."""
        # Get URL mapping
        result = await db.execute(
            select(URLMapping).where(
                URLMapping.short_code == short_code,
                URLMapping.is_active == True,
            )
        )
        url_mapping = result.scalar_one_or_none()

        if url_mapping is None:
            from fastapi import HTTPException, status
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Short URL not found",
            )

        # Check expiration
        from datetime import datetime, timezone
        if url_mapping.expires_at:
            expires_at = url_mapping.expires_at
            # SQLite stores datetimes as naive, ensure timezone-aware for comparison
            if expires_at.tzinfo is None:
                expires_at = expires_at.replace(tzinfo=timezone.utc)
            if expires_at < datetime.now(timezone.utc):
                from fastapi import HTTPException, status
                raise HTTPException(
                    status_code=status.HTTP_410_GONE,
                    detail="Short URL has expired",
                )

        # Record click analytics
        click = ClickAnalytics(
            url_mapping_id=url_mapping.id,
            ip_address=client_ip,
            user_agent=user_agent,
            referer=referer,
        )
        db.add(click)

        # Increment click count
        url_mapping.click_count += 1

        await db.commit()

        # Redirect to original URL
        return RedirectResponse(url=url_mapping.original_url, status_code=307)

    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn

    settings = get_settings()
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
    )