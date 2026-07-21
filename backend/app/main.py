from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.analysis import (
    router as analysis_router,
)
from app.api.routes.health import (
    router as health_router,
)
from app.api.routes.knowledge import (
    router as knowledge_router,
)
from app.api.routes.retrieval import (
    router as retrieval_router,
)
from app.api.routes.semantic import (
    router as semantic_router,
)
from app.api.routes.tickets import (
    router as tickets_router,
)
from app.core.config import settings
from app.core.error_handlers import (
    register_exception_handlers,
)
from app.core.logging import (
    configure_logging,
)
from app.middleware.request_logging import (
    request_logging_middleware,
)

configure_logging(debug=settings.app_debug)


app = FastAPI(
    title=settings.app_name,
    description=("AI Support Ticket Intelligence Platform API"),
    version="0.9.0",
    debug=settings.app_debug,
    root_path=settings.app_root_path,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=False,
    allow_methods=[
        "GET",
        "POST",
        "PATCH",
        "DELETE",
        "OPTIONS",
    ],
    allow_headers=[
        "Accept",
        "Content-Type",
        "X-Request-ID",
    ],
    expose_headers=[
        "X-Request-ID",
    ],
)


app.middleware("http")(request_logging_middleware)

register_exception_handlers(app)


app.include_router(health_router)

app.include_router(tickets_router)

app.include_router(knowledge_router)

app.include_router(retrieval_router)

app.include_router(analysis_router)

app.include_router(semantic_router)


@app.get("/")
def root() -> dict[str, str]:
    docs_path = f"{settings.app_root_path}/docs" if settings.app_root_path else "/docs"

    return {
        "message": "Welcome to SupportIQ",
        "docs": docs_path,
        "version": "0.9.0",
    }
