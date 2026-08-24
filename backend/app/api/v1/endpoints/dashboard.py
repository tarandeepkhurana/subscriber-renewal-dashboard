"""Dashboard endpoints — metrics computed entirely on the server."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.deps import get_subscription_service
from app.schemas.subscription import DashboardMetrics, DashboardResponse
from app.services.subscription_service import SubscriptionService

router = APIRouter(prefix="/dashboard", tags=["dashboard"])

ServiceDep = Annotated[SubscriptionService, Depends(get_subscription_service)]


@router.get("", response_model=DashboardResponse, summary="Metrics + subscription grid")
def get_dashboard(service: ServiceDep) -> DashboardResponse:
    """Single source of truth for the screen, so the UI never recomputes money."""
    return service.dashboard()


@router.get("/metrics", response_model=DashboardMetrics, summary="Headline metrics only")
def get_metrics(service: ServiceDep) -> DashboardMetrics:
    return service.metrics()
