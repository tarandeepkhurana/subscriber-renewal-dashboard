"""Application-wide configuration.

Everything that the business rules depend on (the renewal alert window, the
"current date" the Date Intersect Calculator measures against, months per year
used by the Cost Uniformity Engine) lives here so the rules stay tweakable
without touching the services that implement them.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from datetime import date


def _reference_date_from_env() -> date:
    """The fixed 'current date' all renewal maths is evaluated against.

    Defaults to the real system date; override with REFERENCE_DATE=YYYY-MM-DD
    to freeze the dashboard (useful for demos and deterministic tests).
    """
    raw = os.getenv("REFERENCE_DATE", "").strip()
    if raw:
        return date.fromisoformat(raw)
    return date.today()


@dataclass(frozen=True)
class Settings:
    app_name: str = "Subscription Tracker & Renewal Dashboard"
    api_v1_prefix: str = "/api/v1"

    # Cost Uniformity Engine
    months_per_year: int = 12
    currency_symbol: str = "$"
    currency_code: str = "USD"

    # Date Intersect Calculator
    renewal_alert_window_days: int = 7

    # Guard rails for validation
    max_cost: float = 1_000_000.0
    max_name_length: int = 60

    reference_date: date = field(default_factory=_reference_date_from_env)


settings = Settings()
