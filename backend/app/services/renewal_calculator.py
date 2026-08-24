"""Date Intersect Calculator.

Evaluates each subscription's parsed renewal date against a fixed current date
(`settings.reference_date`) to work out exactly how many days remain until the
next billing event, and flags the ones that meet the urgent criteria.
"""

from __future__ import annotations

from datetime import date

from app.core.config import settings
from app.models.subscription import Subscription


class RenewalUrgency(str):
    OVERDUE = "overdue"
    RENEWING_SOON = "renewing_soon"
    SCHEDULED = "scheduled"


class DateIntersectCalculator:
    """Days-until-renewal maths against a single fixed reference date."""

    def __init__(
        self,
        reference_date: date | None = None,
        alert_window_days: int = settings.renewal_alert_window_days,
    ) -> None:
        self._reference_date = reference_date or settings.reference_date
        self._alert_window_days = alert_window_days

    @property
    def reference_date(self) -> date:
        return self._reference_date

    @property
    def alert_window_days(self) -> int:
        return self._alert_window_days

    def days_until(self, renewal_date: date) -> int:
        """Exact number of days between the fixed current date and renewal.

        Negative means the renewal date has already passed.
        """
        return (renewal_date - self._reference_date).days

    def is_renewing_soon(self, renewal_date: date) -> bool:
        """Urgent criteria: renews today or within the alert window (7 days)."""
        return 0 <= self.days_until(renewal_date) <= self._alert_window_days

    def urgency(self, renewal_date: date) -> str:
        days = self.days_until(renewal_date)
        if days < 0:
            return RenewalUrgency.OVERDUE
        if days <= self._alert_window_days:
            return RenewalUrgency.RENEWING_SOON
        return RenewalUrgency.SCHEDULED

    def upcoming_alert_count(self, subscriptions: list[Subscription]) -> int:
        """How many ACTIVE subscriptions bill within the alert window.

        Paused subscriptions will not actually charge the user, so they never
        raise an alert.
        """
        return sum(
            1
            for s in subscriptions
            if s.is_active and self.is_renewing_soon(s.next_renewal_date)
        )


renewal_calculator = DateIntersectCalculator()
