/** Renders the metrics row from server-computed values only. */

import { money, prettyDate } from "../utils/format.js";

const el = {
  burn: document.getElementById("metric-burn"),
  burnFoot: document.getElementById("metric-burn-foot"),
  alerts: document.getElementById("metric-alerts"),
  alertsFoot: document.getElementById("metric-alerts-foot"),
  savings: document.getElementById("metric-savings"),
  savingsFoot: document.getElementById("metric-savings-foot"),
  referenceDate: document.getElementById("reference-date"),
  currencyPrefix: document.getElementById("currency-prefix"),
};

function flash(node) {
  node.classList.remove("is-flashing");
  void node.offsetWidth; // restart the animation
  node.classList.add("is-flashing");
}

export function renderMetrics(metrics, { animate = false } = {}) {
  const symbol = metrics.currency_symbol;

  el.burn.textContent = money(metrics.total_monthly_burn, symbol);
  el.burnFoot.textContent =
    `${metrics.active_count} active · ${money(metrics.projected_yearly_burn, symbol)} / year`;

  el.alerts.textContent = String(metrics.upcoming_renewals_count);
  el.alerts.classList.toggle("is-alerting", metrics.upcoming_renewals_count > 0);
  el.alertsFoot.textContent = `Billing within the next ${metrics.alert_window_days} days`;

  el.savings.textContent = money(metrics.potential_monthly_savings, symbol);
  el.savingsFoot.textContent =
    metrics.paused_count > 0
      ? `${metrics.paused_count} paused · excluded from burn rate`
      : "Pause a row to simulate savings";

  el.referenceDate.textContent = prettyDate(metrics.reference_date);
  el.currencyPrefix.textContent = symbol;

  if (animate) {
    flash(el.burn);
    flash(el.savings);
  }
}
