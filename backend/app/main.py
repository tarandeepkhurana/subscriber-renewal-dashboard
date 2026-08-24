"""FastAPI application factory.

Serves the JSON API under /api/v1 and the static dashboard UI at /.
"""

from __future__ import annotations

import mimetypes
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.exceptions import register_exception_handlers

FRONTEND_DIR = Path(__file__).resolve().parents[2] / "frontend"

# Windows reads MIME types from the registry, where .js is sometimes mapped to
# text/plain — which would stop the browser from loading the ES modules.
mimetypes.add_type("text/javascript", ".js")
mimetypes.add_type("text/css", ".css")


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        version="1.0.0",
        description=(
            "Aggregates recurring SaaS and streaming subscriptions, normalises "
            "every billing cycle to a monthly rate, and tracks upcoming renewals."
        ),
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    register_exception_handlers(app)
    app.include_router(api_router, prefix=settings.api_v1_prefix)

    @app.get("/health", tags=["system"])
    def health() -> dict[str, str]:
        return {"status": "ok", "reference_date": settings.reference_date.isoformat()}

    if FRONTEND_DIR.exists():
        app.mount(
            "/static", StaticFiles(directory=FRONTEND_DIR), name="static"
        )

        @app.get("/", include_in_schema=False)
        def index() -> FileResponse:
            return FileResponse(FRONTEND_DIR / "index.html")

    return app


app = create_app()
