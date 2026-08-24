"""Application service — the only place endpoints talk to.

Orchestrates the repository, the Cost Uniformity Engine and the Date Intersect
Calculator, and is responsible for turning stored entities into the enriched
read-models the dashboard renders.
"""

from __future__ import annotations

from app.core.config import settings
from app.core.exceptions import DuplicateSubscriptionError, SubscriptionNotFoundError
from app.models.subscription import Subscription, SubscriptionStatus
from app.repositories.subscription_repository import SubscriptionRepository
from app.schemas.subscription import (
    DashboardMetrics,
    DashboardResponse,
    SubscriptionCreate,
    SubscriptionRead,
)
from app.services.cost_engine import CostUniformityEngine
from app.services.renewal_calculator import DateIntersectCalculator


class SubscriptionService:
    def __init__(
        self,
        repository: SubscriptionRepository,
        cost_engine: CostUniformityEngine,
        renewal_calculator: DateIntersectCalculator,
    ) -> None:
        self._repository = repository
        self._cost = cost_engine
        self._renewal = renewal_calculator

    # ---------- commands ----------

    def create(self, payload: SubscriptionCreate) -> SubscriptionRead:
        if self._repository.find_by_name(payload.name):
            raise DuplicateSubscriptionError(payload.name)

        subscription = Subscription(
            name=payload.name,
            cost=payload.cost,
            billing_cycle=payload.billing_cycle,
            next_renewal_date=payload.next_renewal_date,
            status=payload.status,
        )
        self._repository.add(subscription)
        return self._to_read_model(subscription)

    def set_status(
        self, subscription_id: str, status: SubscriptionStatus | None = None
    ) -> SubscriptionRead:
        """Pause/resume. The row is never removed from the collection —
        pausing only changes state so its cost drops out of the burn rate."""
        subscription = self._require(subscription_id)
        if status is None:
            subscription.toggle_status()
        else:
            subscription.set_status(status)
        self._repository.update(subscription)
        return self._to_read_model(subscription)

    def delete(self, subscription_id: str) -> None:
        self._require(subscription_id)
        self._repository.delete(subscription_id)

    # ---------- queries ----------

    def list(self) -> list[SubscriptionRead]:
        subscriptions = sorted(
            self._repository.list(), key=lambda s: (s.next_renewal_date, s.name.casefold())
        )
        return [self._to_read_model(s) for s in subscriptions]

    def get(self, subscription_id: str) -> SubscriptionRead:
        return self._to_read_model(self._require(subscription_id))

    def metrics(self) -> DashboardMetrics:
        subscriptions = self._repository.list()
        monthly_burn = self._cost.total_monthly_burn(subscriptions)
        return DashboardMetrics(
            total_monthly_burn=monthly_burn,
            upcoming_renewals_count=self._renewal.upcoming_alert_count(subscriptions),
            active_count=sum(1 for s in subscriptions if s.is_active),
            paused_count=sum(1 for s in subscriptions if not s.is_active),
            total_count=len(subscriptions),
            potential_monthly_savings=self._cost.paused_monthly_savings(subscriptions),
            projected_yearly_burn=round(monthly_burn * settings.months_per_year, 2),
            currency_symbol=settings.currency_symbol,
            currency_code=settings.currency_code,
            reference_date=self._renewal.reference_date,
            alert_window_days=self._renewal.alert_window_days,
        )

    def dashboard(self) -> DashboardResponse:
        """One call powers the whole screen: metrics + enriched grid rows."""
        return DashboardResponse(metrics=self.metrics(), subscriptions=self.list())

    # ---------- internals ----------

    def _require(self, subscription_id: str) -> Subscription:
        subscription = self._repository.get(subscription_id)
        if subscription is None:
            raise SubscriptionNotFoundError(subscription_id)
        return subscription

    def _to_read_model(self, subscription: Subscription) -> SubscriptionRead:
        days = self._renewal.days_until(subscription.next_renewal_date)
        urgency = self._renewal.urgency(subscription.next_renewal_date)
        return SubscriptionRead(
            id=subscription.id,
            name=subscription.name,
            cost=subscription.cost,
            billing_cycle=subscription.billing_cycle,
            next_renewal_date=subscription.next_renewal_date,
            status=subscription.status,
            is_active=subscription.is_active,
            monthly_cost=self._cost.monthly_equivalent(subscription),
            yearly_cost=self._cost.to_yearly(subscription.cost, subscription.billing_cycle),
            days_until_renewal=days,
            is_renewing_soon=self._renewal.is_renewing_soon(subscription.next_renewal_date),
            urgency=urgency,
            renewal_label=self._renewal_label(days),
        )

    @staticmethod
    def _renewal_label(days: int) -> str:
        if days < 0:
            return f"Overdue by {abs(days)} day{'s' if abs(days) != 1 else ''}"
        if days == 0:
            return "Renews today"
        if days == 1:
            return "Renews tomorrow"
        return f"In {days} days"
