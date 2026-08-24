"""Unit tests for the two rule engines (stdlib unittest — no extra deps).

Run from the repo root:
    venv/Scripts/python -m unittest discover -s tests -v
"""

from __future__ import annotations

import sys
import unittest
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from app.models.subscription import BillingCycle, Subscription, SubscriptionStatus
from app.services.cost_engine import CostUniformityEngine
from app.services.renewal_calculator import DateIntersectCalculator

TODAY = date(2026, 8, 24)


def make(name: str, cost: float, cycle: BillingCycle, days: int, status=SubscriptionStatus.ACTIVE):
    return Subscription(
        name=name,
        cost=cost,
        billing_cycle=cycle,
        next_renewal_date=TODAY + timedelta(days=days),
        status=status,
    )


class CostUniformityEngineTests(unittest.TestCase):
    def setUp(self) -> None:
        self.engine = CostUniformityEngine()

    def test_monthly_cost_is_unchanged(self):
        self.assertEqual(self.engine.to_monthly(15.49, BillingCycle.MONTHLY), 15.49)

    def test_yearly_cost_is_normalised_to_a_monthly_rate(self):
        self.assertEqual(self.engine.to_monthly(120.0, BillingCycle.YEARLY), 10.0)
        self.assertEqual(self.engine.to_monthly(599.88, BillingCycle.YEARLY), 49.99)

    def test_monthly_cost_is_annualised(self):
        self.assertEqual(self.engine.to_yearly(10.0, BillingCycle.MONTHLY), 120.0)

    def test_burn_rate_excludes_paused_subscriptions(self):
        subs = [
            make("A", 10.0, BillingCycle.MONTHLY, 5),
            make("B", 120.0, BillingCycle.YEARLY, 30),  # -> 10.00 / month
            make("C", 25.0, BillingCycle.MONTHLY, 9, SubscriptionStatus.PAUSED),
        ]
        self.assertEqual(self.engine.total_monthly_burn(subs), 20.0)
        self.assertEqual(self.engine.paused_monthly_savings(subs), 25.0)


class DateIntersectCalculatorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.calc = DateIntersectCalculator(reference_date=TODAY, alert_window_days=7)

    def test_days_until_counts_from_the_fixed_current_date(self):
        self.assertEqual(self.calc.days_until(TODAY + timedelta(days=3)), 3)
        self.assertEqual(self.calc.days_until(TODAY), 0)
        self.assertEqual(self.calc.days_until(TODAY - timedelta(days=2)), -2)

    def test_seven_day_window_is_inclusive(self):
        self.assertTrue(self.calc.is_renewing_soon(TODAY))
        self.assertTrue(self.calc.is_renewing_soon(TODAY + timedelta(days=7)))
        self.assertFalse(self.calc.is_renewing_soon(TODAY + timedelta(days=8)))

    def test_past_dates_are_overdue_not_renewing_soon(self):
        past = TODAY - timedelta(days=1)
        self.assertFalse(self.calc.is_renewing_soon(past))
        self.assertEqual(self.calc.urgency(past), "overdue")

    def test_alert_count_ignores_paused_rows(self):
        subs = [
            make("A", 10.0, BillingCycle.MONTHLY, 2),
            make("B", 10.0, BillingCycle.MONTHLY, 6, SubscriptionStatus.PAUSED),
            make("C", 10.0, BillingCycle.MONTHLY, 40),
        ]
        self.assertEqual(self.calc.upcoming_alert_count(subs), 1)


if __name__ == "__main__":
    unittest.main()
