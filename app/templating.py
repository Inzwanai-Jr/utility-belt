"""Shared Jinja2Templates instance for the application."""

from fastapi.templating import Jinja2Templates

# Shared templates instance used by both main app and tools router
templates = Jinja2Templates(directory="app/templates")