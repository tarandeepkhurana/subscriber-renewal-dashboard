"""Persistence layer.

An in-memory store behind a narrow interface, so swapping in SQLAlchemy/Mongo
later means writing one new class and changing a single wiring line — no
service or endpoint code moves.
"""

from __future__ import annotations

import threading
from datetime import date, timedelta

from app.core.config import settings
from app.models.subscription import BillingCycle, Subscription, SubscriptionStatus


class SubscriptionRepository:
    """Thread-safe in-memory collection of subscriptions."""

    def __init__(self) -> None:
        self._items: dict[str, Subscription] = {}
        self._lock = threading.Lock()

    def list(self) -> list[Subscription]:
        with self._lock:
            return list(self._items.values())

    def get(self, subscription_id: str) -> Subscription | None:
        with self._lock:
            return self._items.get(subscription_id)

    def find_by_name(self, name: str) -> Subscription | None:
        target = name.strip().casefold()
        with self._lock:
            for item in self._items.values():
                if item.name.casefold() == target:
                    return item
        return None

    def add(self, subscription: Subscription) -> Subscription:
        with self._lock:
            self._items[subscription.id] = subscription
        return subscription

    def update(self, subscription: Subscription) -> Subscription:
        with self._lock:
            self._items[subscription.id] = subscription
        return subscription

    def delete(self, subscription_id: str) -> bool:
        with self._lock:
            return self._items.pop(subscription_id, None) is not None

    def clear(self) -> None:
        with self._lock:
            self._items.clear()


def seed(repository: SubscriptionRepository) -> SubscriptionRepository:
    """Demo data anchored to the reference date so the 7-day window is visible."""
    today = settings.reference_date
    samples = [
        ("Netflix", 15.49, BillingCycle.MONTHLY, today + timedelta(days=3), SubscriptionStatus.ACTIVE),
        ("Spotify Premium", 11.99, BillingCycle.MONTHLY, today + timedelta(days=6), SubscriptionStatus.ACTIVE),
        ("Adobe Creative Cloud", 599.88, BillingCycle.YEARLY, today + timedelta(days=45), SubscriptionStatus.ACTIVE),
        ("Notion Plus", 96.00, BillingCycle.YEARLY, today + timedelta(days=12), SubscriptionStatus.ACTIVE),
        ("GitHub Copilot", 10.00, BillingCycle.MONTHLY, today + timedelta(days=21), SubscriptionStatus.PAUSED),
    ]
    for name, cost, cycle, renewal, status in samples:
        repository.add(
            Subscription(
                name=name,
                cost=cost,
                billing_cycle=cycle,
                next_renewal_date=renewal,
                status=status,
            )
        )
    return repository


subscription_repository = seed(SubscriptionRepository())
