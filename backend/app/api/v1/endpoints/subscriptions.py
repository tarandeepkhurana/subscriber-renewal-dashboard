"""Subscription endpoints — thin HTTP adapters over SubscriptionService."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.api.deps import get_subscription_service
from app.schemas.subscription import (
    SubscriptionCreate,
    SubscriptionRead,
    SubscriptionStatusUpdate,
)
from app.services.subscription_service import SubscriptionService

router = APIRouter(prefix="/subscriptions", tags=["subscriptions"])

ServiceDep = Annotated[SubscriptionService, Depends(get_subscription_service)]


@router.get("", response_model=list[SubscriptionRead], summary="List subscriptions")
def list_subscriptions(service: ServiceDep) -> list[SubscriptionRead]:
    return service.list()


@router.post(
    "",
    response_model=SubscriptionRead,
    status_code=status.HTTP_201_CREATED,
    summary="Add a subscription from the entry form",
)
def create_subscription(payload: SubscriptionCreate, service: ServiceDep) -> SubscriptionRead:
    return service.create(payload)


@router.get("/{subscription_id}", response_model=SubscriptionRead)
def get_subscription(subscription_id: str, service: ServiceDep) -> SubscriptionRead:
    return service.get(subscription_id)


@router.patch(
    "/{subscription_id}/status",
    response_model=SubscriptionRead,
    summary="Toggle or set Active / Paused",
)
def update_status(
    subscription_id: str,
    payload: SubscriptionStatusUpdate,
    service: ServiceDep,
) -> SubscriptionRead:
    """Never deletes the row — it only flips state, which is what removes the
    cost from the monthly burn rate metric."""
    return service.set_status(subscription_id, payload.status)


@router.delete("/{subscription_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_subscription(subscription_id: str, service: ServiceDep) -> None:
    service.delete(subscription_id)
