from collections.abc import AsyncIterator
from pathlib import Path

import pytest
from asgi_lifespan import LifespanManager
from httpx import ASGITransport, AsyncClient

from app.config import Settings
from app.main import create_app


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


@pytest.fixture
async def client(anyio_backend: str, tmp_path: Path) -> AsyncIterator[AsyncClient]:
    settings = Settings(
        api_key="test-key",
        database_url=f"sqlite+aiosqlite:///{tmp_path / 'test.db'}",
    )
    async with LifespanManager(create_app(settings)) as manager:
        async with AsyncClient(
            transport=ASGITransport(app=manager.app),
            base_url="http://test",
            headers={"X-API-Key": "test-key"},
        ) as client:
            yield client
