import logging
from time import perf_counter
from uuid import uuid4

from fastapi import Request
from starlette.middleware.base import (
    RequestResponseEndpoint,
)
from starlette.responses import Response

logger = logging.getLogger("supportiq.request")


async def request_logging_middleware(
    request: Request,
    call_next: RequestResponseEndpoint,
) -> Response:
    incoming_request_id = request.headers.get("X-Request-ID")

    request_id = incoming_request_id.strip() if incoming_request_id else str(uuid4())

    if not request_id:
        request_id = str(uuid4())

    request.state.request_id = request_id

    started_at = perf_counter()

    try:
        response = await call_next(request)

    except Exception:
        duration_ms = round(
            (perf_counter() - started_at) * 1000,
            2,
        )

        logger.exception(
            "http_request_failed",
            extra={
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "duration_ms": duration_ms,
            },
        )

        raise

    duration_ms = round(
        (perf_counter() - started_at) * 1000,
        2,
    )

    response.headers["X-Request-ID"] = request_id

    logger.info(
        "http_request_completed",
        extra={
            "request_id": request_id,
            "method": request.method,
            "path": request.url.path,
            "status_code": (response.status_code),
            "duration_ms": duration_ms,
        },
    )

    return response
