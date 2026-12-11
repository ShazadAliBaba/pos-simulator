"""Health check: lets you (and later the health monitor) see that the API and database are up."""

from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Response, status
from pydantic import BaseModel

from app.config import Settings, get_settings
from app.db import check_database

router = APIRouter(tags=["health"])


class HealthResponse(BaseModel):
    status: Literal["ok", "degraded"]
    app: str
    env: str
    database: Literal["ok", "down"]


@router.get(
    "/health",
    response_model=HealthResponse,
    responses={503: {"model": HealthResponse, "description": "The database is unreachable"}},
)
def health(
    response: Response,
    settings: Annotated[Settings, Depends(get_settings)],
    database_up: Annotated[bool, Depends(check_database)],
) -> HealthResponse:
    # 503 lets monitors and load balancers spot a problem from the status code alone.
    if not database_up:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return HealthResponse(
        status="ok" if database_up else "degraded",
        app=settings.app_name,
        env=settings.app_env,
        database="ok" if database_up else "down",
    )
