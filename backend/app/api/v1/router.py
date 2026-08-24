"""Aggregates every v1 endpoint module into one router."""

from __future__ import annotations

from fastapi import APIRouter

from app.api.v1.endpoints import dashboard, subscriptions

api_router = APIRouter()
api_router.include_router(subscriptions.router)
api_router.include_router(dashboard.router)
