from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from app.db import check_database
from app.main import app

client = TestClient(app)


@pytest.fixture
def database_up() -> Iterator[None]:
    """Pretend the database answers, so this test doesn't need Docker running."""
    app.dependency_overrides[check_database] = lambda: True
    yield
    app.dependency_overrides.clear()


@pytest.fixture
def database_down() -> Iterator[None]:
    """Pretend the database is unreachable."""
    app.dependency_overrides[check_database] = lambda: False
    yield
    app.dependency_overrides.clear()


@pytest.mark.usefixtures("database_up")
def test_health_returns_ok_when_database_is_up() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["database"] == "ok"
    assert body["app"]
    assert body["env"] in {"development", "test", "production"}


@pytest.mark.usefixtures("database_down")
def test_health_returns_503_when_database_is_down() -> None:
    response = client.get("/health")

    assert response.status_code == 503
    body = response.json()
    assert body["status"] == "degraded"
    assert body["database"] == "down"
