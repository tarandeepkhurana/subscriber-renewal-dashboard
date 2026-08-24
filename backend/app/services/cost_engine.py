"""Cost Uniformity Engine.

Subscriptions arrive on different billing cycles, so raw costs are not
comparable. Every cost is normalised to a *monthly equivalent* before it is
allowed anywhere near a dashboard metric.
"""

from __future__ import annotations

from app.core.config import settings
from app.models.subscription import BillingCycle, Subscription


class CostUniformityEngine:
    """Normalises any billing cycle down to a monthly rate."""

    def __init__(self, months_per_year: int = settings.months_per_year) -> None:
        self._months_per_year = months_per_year

    def to_monthly(self, cost: float, billing_cycle: BillingCycle) -> float:
        """Return the monthly equivalent of `cost` for the given cycle."""
        if billing_cycle is BillingCycle.YEARLY:
            return round(cost / self._months_per_year, 2)
        return round(float(cost), 2)

    def to_yearly(self, cost: float, billing_cycle: BillingCycle) -> float:
        """Return the annualised equivalent — used for the savings simulation."""
        if billing_cycle is BillingCycle.YEARLY:
            return round(float(cost), 2)
        return round(cost * self._months_per_year, 2)

    def monthly_equivalent(self, subscription: Subscription) -> float:
        return self.to_monthly(subscription.cost, subscription.billing_cycle)

    def total_monthly_burn(self, subscriptions: list[Subscription]) -> float:
        """Sum of monthly equivalents for ACTIVE subscriptions only.

        Paused rows stay in the collection but are excluded here — that is what
        makes pausing behave as a real-time savings simulation.
        """
        return round(
            sum(self.monthly_equivalent(s) for s in subscriptions if s.is_active), 2
        )

    def paused_monthly_savings(self, subscriptions: list[Subscription]) -> float:
        """Monthly spend currently avoided because those rows are paused."""
        return round(
            sum(self.monthly_equivalent(s) for s in subscriptions if not s.is_active), 2
        )


cost_engine = CostUniformityEngine()
