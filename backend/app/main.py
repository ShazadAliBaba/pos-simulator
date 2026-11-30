"""Creates the FastAPI app and plugs in the routers. No business logic here."""

from fastapi import FastAPI

from app.config import get_settings
from app.routers import health

settings = get_settings()

app = FastAPI(title=settings.app_name)

app.include_router(health.router)
