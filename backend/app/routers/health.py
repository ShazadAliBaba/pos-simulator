"""Health check: lets you (and later the health monitor) see that the API is up."""

from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.config import Settings, get_settings

router = APIRouter(tags=["health"])


class HealthResponse(BaseModel):
    status: str
    app: str
    env: str


@router.get("/health", response_model=HealthResponse)
def health(settings: Annotated[Settings, Depends(get_settings)]) -> HealthResponse:
    # Phase 2 adds a database check here.
    return HealthResponse(status="ok", app=settings.app_name, env=settings.app_env)
