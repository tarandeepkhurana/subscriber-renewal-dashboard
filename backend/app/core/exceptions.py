"""Domain errors and the handlers that translate them into HTTP responses."""

from __future__ import annotations

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


class AppError(Exception):
    """Base class for errors raised by the domain / service layer."""

    status_code: int = status.HTTP_400_BAD_REQUEST

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class SubscriptionNotFoundError(AppError):
    status_code = status.HTTP_404_NOT_FOUND

    def __init__(self, subscription_id: str) -> None:
        super().__init__(f"Subscription '{subscription_id}' does not exist.")


class DuplicateSubscriptionError(AppError):
    status_code = status.HTTP_409_CONFLICT

    def __init__(self, name: str) -> None:
        super().__init__(f"A subscription named '{name}' is already being tracked.")


def register_exception_handlers(app: FastAPI) -> None:
    """Attach a uniform error envelope: {"error": {"message", "details"}}."""

    @app.exception_handler(AppError)
    async def _app_error_handler(_: Request, exc: AppError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={"error": {"message": exc.message, "details": []}},
        )

    @app.exception_handler(RequestValidationError)
    async def _validation_handler(_: Request, exc: RequestValidationError) -> JSONResponse:
        details = [
            {
                "field": ".".join(str(part) for part in err["loc"] if part != "body"),
                "message": err["msg"],
            }
            for err in exc.errors()
        ]
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={
                "error": {
                    "message": "The submitted subscription details are invalid.",
                    "details": details,
                }
            },
        )
