from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import TypedDict

from fastapi import FastAPI
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config import Settings
from app.middleware import RequestLogMiddleware
from app.models import Base
from app.routes import router


class State(TypedDict):
    settings: Settings
    session_factory: async_sessionmaker[AsyncSession]


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[State]:
        engine = create_async_engine(settings.database_url)
        try:
            async with engine.begin() as connection:
                await connection.run_sync(Base.metadata.create_all)
            yield {
                "settings": settings,
                "session_factory": async_sessionmaker(engine, expire_on_commit=False),
            }
        finally:
            await engine.dispose()

    app = FastAPI(title="Reading Log", lifespan=lifespan)
    app.add_middleware(RequestLogMiddleware)
    app.include_router(router)

    @app.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    return app
