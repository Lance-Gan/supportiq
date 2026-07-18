from fastapi import FastAPI

from app.api.routes.health import router as health_router
from app.api.routes.tickets import router as tickets_router
from app.core.config import settings


app = FastAPI(
    title=settings.app_name,
    description="AI Support Ticket Intelligence Platform API",
    version="0.2.0",
    debug=settings.app_debug,
)


app.include_router(health_router)
app.include_router(tickets_router)


@app.get("/")
def root() -> dict[str, str]:
    return {
        "message": "Welcome to SupportIQ",
        "docs": "/docs",
    }