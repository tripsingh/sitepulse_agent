"""Central exception handling for the AI microservice."""

from __future__ import annotations

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.config.logging_config import get_logger
from app.utils.exceptions import AppError

logger = get_logger(__name__)


def _error_envelope(message: str, error_code: str, request: Request) -> dict:
    return {
        "success": False,
        "message": message,
        "data": None,
        "metadata": {
            "request_id": getattr(request.state, "request_id", None),
            "error_code": error_code,
        },
    }


def register_exception_handlers(app: FastAPI) -> None:
    """Register all global exception handlers on the FastAPI app."""

    @app.exception_handler(AppError)
    async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
        logger.error(
            "AppError [%s]: %s | path=%s", exc.error_code, exc.message, request.url.path
        )
        return JSONResponse(
            status_code=exc.status_code,
            content=_error_envelope(exc.message, exc.error_code, request),
        )

    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        logger.warning("Validation error on %s: %s", request.url.path, exc.errors())
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content=_error_envelope(
                "Request validation failed", "validation_error", request
            )
            | {"data": {"errors": exc.errors()}},
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        logger.exception("Unhandled exception on %s: %s", request.url.path, exc)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=_error_envelope(
                "An unexpected internal error occurred", "internal_error", request
            ),
        )
