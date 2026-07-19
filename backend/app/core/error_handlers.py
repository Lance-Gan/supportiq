import logging

from fastapi import (
    FastAPI,
    Request,
)
from fastapi.encoders import (
    jsonable_encoder,
)
from fastapi.exceptions import (
    RequestValidationError,
)
from starlette.exceptions import (
    HTTPException as StarletteHTTPException,
)
from starlette.responses import (
    JSONResponse,
)

from app.core.exceptions import (
    AppException,
)

logger = logging.getLogger("supportiq.error")


def get_request_id(
    request: Request,
) -> str:
    return getattr(
        request.state,
        "request_id",
        "unknown",
    )


def build_error_content(
    *,
    code: str,
    message: str,
    request_id: str,
    details: object | None = None,
) -> dict[str, object]:
    error_body: dict[str, object] = {
        "code": code,
        "message": message,
        "request_id": request_id,
    }

    if details is not None:
        error_body["details"] = jsonable_encoder(details)

    return {
        "error": error_body,
    }


async def app_exception_handler(
    request: Request,
    exception: AppException,
) -> JSONResponse:
    request_id = get_request_id(request)

    return JSONResponse(
        status_code=(exception.status_code),
        content=build_error_content(
            code=exception.code,
            message=exception.message,
            request_id=request_id,
            details=exception.details,
        ),
        headers={
            "X-Request-ID": request_id,
        },
    )


async def http_exception_handler(
    request: Request,
    exception: StarletteHTTPException,
) -> JSONResponse:
    request_id = get_request_id(request)

    if exception.status_code == 404:
        code = "not_found"
    elif exception.status_code == 409:
        code = "conflict"
    else:
        code = "http_error"

    if isinstance(
        exception.detail,
        str,
    ):
        message = exception.detail
        details = None
    else:
        message = "Request failed"
        details = exception.detail

    return JSONResponse(
        status_code=(exception.status_code),
        content=build_error_content(
            code=code,
            message=message,
            request_id=request_id,
            details=details,
        ),
        headers={
            "X-Request-ID": request_id,
        },
    )


async def validation_exception_handler(
    request: Request,
    exception: RequestValidationError,
) -> JSONResponse:
    request_id = get_request_id(request)

    return JSONResponse(
        status_code=422,
        content=build_error_content(
            code="validation_error",
            message=("Request validation failed"),
            request_id=request_id,
            details=exception.errors(),
        ),
        headers={
            "X-Request-ID": request_id,
        },
    )


async def unhandled_exception_handler(
    request: Request,
    exception: Exception,
) -> JSONResponse:
    request_id = get_request_id(request)

    logger.error(
        "unhandled_exception",
        extra={
            "request_id": request_id,
            "method": request.method,
            "path": request.url.path,
            "status_code": 500,
        },
        exc_info=(
            type(exception),
            exception,
            exception.__traceback__,
        ),
    )

    return JSONResponse(
        status_code=500,
        content=build_error_content(
            code=("internal_server_error"),
            message=("An unexpected error occurred"),
            request_id=request_id,
        ),
        headers={
            "X-Request-ID": request_id,
        },
    )


def register_exception_handlers(
    app: FastAPI,
) -> None:
    app.add_exception_handler(
        AppException,
        app_exception_handler,
    )

    app.add_exception_handler(
        StarletteHTTPException,
        http_exception_handler,
    )

    app.add_exception_handler(
        RequestValidationError,
        validation_exception_handler,
    )

    app.add_exception_handler(
        Exception,
        unhandled_exception_handler,
    )
