"""Dependency wiring — the single place concrete implementations are chosen."""

from __future__ import annotations

from functools import lru_cache

from app.repositories.subscription_repository import subscription_repository
from app.services.cost_engine import cost_engine
from app.services.renewal_calculator import renewal_calculator
from app.services.subscription_service import SubscriptionService


@lru_cache(maxsize=1)
def get_subscription_service() -> SubscriptionService:
    return SubscriptionService(
        repository=subscription_repository,
        cost_engine=cost_engine,
        renewal_calculator=renewal_calculator,
    )
