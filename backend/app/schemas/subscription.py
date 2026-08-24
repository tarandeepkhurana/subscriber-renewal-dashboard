"""Request / response contracts. All validation lives here (server side)."""

from __future__ import annotations

from datetime import date

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.core.config import settings
from app.models.subscription import BillingCycle, SubscriptionStatus


class SubscriptionCreate(BaseModel):
    """Payload produced by the onboarding entry form."""

    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    name: str = Field(..., min_length=1, max_length=settings.max_name_length)
    cost: float = Field(..., gt=0, le=settings.max_cost)
    billing_cycle: BillingCycle
    next_renewal_date: date
    status: SubscriptionStatus = SubscriptionStatus.ACTIVE

    @field_validator("name")
    @classmethod
    def _name_not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Service name cannot be empty.")
        return value.strip()

    @field_validator("cost")
    @classmethod
    def _round_cost(cls, value: float) -> float:
        return round(value, 2)


class SubscriptionStatusUpdate(BaseModel):
    """Explicit Active/Paused set. Omit `status` to flip the current one."""

    model_config = ConfigDict(extra="forbid")

    status: SubscriptionStatus | None = None


class SubscriptionRead(BaseModel):
    """A subscription plus everything the server derived for it."""

    id: str
    name: str
    cost: float
    billing_cycle: BillingCycle
    next_renewal_date: date
    status: SubscriptionStatus
    is_active: bool

    # Cost Uniformity Engine output
    monthly_cost: float
    yearly_cost: float

    # Date Intersect Calculator output
    days_until_renewal: int
    is_renewing_soon: bool
    urgency: str
    renewal_label: str


class DashboardMetrics(BaseModel):
    """The two headline cards, plus supporting context for the UI."""

    total_monthly_burn: float
    upcoming_renewals_count: int
    active_count: int
    paused_count: int
    total_count: int
    potential_monthly_savings: float
    projected_yearly_burn: float
    currency_symbol: str
    currency_code: str
    reference_date: date
    alert_window_days: int


class DashboardResponse(BaseModel):
    metrics: DashboardMetrics
    subscriptions: list[SubscriptionRead]
