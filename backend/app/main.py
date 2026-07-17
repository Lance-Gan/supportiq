from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

from fastapi import FastAPI

from app.api.routes.health import router as health_router
from app.api.routes.tickets import router as tickets_router
from app.core.config import settings
from app.db.base import Base
from app.db.session import engine
from app.models import Ticket


@asynccontextmanager
async def lifespan(
    app: FastAPI,
) -> AsyncIterator[None]:
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title=settings.app_name,
    description=(
        "AI Support Ticket Intelligence Platform API"
    ),
    version="0.1.0",
    debug=settings.app_debug,
    lifespan=lifespan,
)


app.include_router(health_router)
app.include_router(tickets_router)


@app.get("/")
def root() -> dict[str, str]:
    return {
        "message": "Welcome to SupportIQ",
        "docs": "/docs",
    }