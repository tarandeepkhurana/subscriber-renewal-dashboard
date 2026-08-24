"""Domain entity for a tracked subscription.

This is the shape that is persisted. Anything *derived* (monthly equivalent
cost, days until renewal, "renewing soon" flag) is computed by the service
layer on read so the stored data never goes stale.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from enum import Enum


class BillingCycle(str, Enum):
    MONTHLY = "monthly"
    YEARLY = "yearly"


class SubscriptionStatus(str, Enum):
    ACTIVE = "active"
    PAUSED = "paused"


def _new_id() -> str:
    return uuid.uuid4().hex[:12]


def _now() -> datetime:
    return datetime.now(timezone.utc)


@dataclass
class Subscription:
    name: str
    cost: float
    billing_cycle: BillingCycle
    next_renewal_date: date
    status: SubscriptionStatus = SubscriptionStatus.ACTIVE
    id: str = field(default_factory=_new_id)
    created_at: datetime = field(default_factory=_now)
    updated_at: datetime = field(default_factory=_now)

    @property
    def is_active(self) -> bool:
        return self.status is SubscriptionStatus.ACTIVE

    def set_status(self, status: SubscriptionStatus) -> None:
        self.status = status
        self.updated_at = _now()

    def toggle_status(self) -> SubscriptionStatus:
        self.set_status(
            SubscriptionStatus.PAUSED if self.is_active else SubscriptionStatus.ACTIVE
        )
        return self.status
