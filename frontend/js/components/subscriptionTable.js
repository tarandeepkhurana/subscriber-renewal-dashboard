/**
 * Subscription grid.
 *
 * Every flag it paints (`is_renewing_soon`, `urgency`, `renewal_label`,
 * `monthly_cost`) is decided by the backend; this module only styles it.
 */

import { escapeHtml, money, prettyDate, titleCase } from "../utils/format.js";

const tbody = document.getElementById("grid-body");
const emptyState = document.getElementById("empty-state");
const countLabel = document.getElementById("grid-count");

function badge(subscription) {
  if (subscription.urgency === "overdue") {
    return '<span class="chip chip--overdue">Overdue</span>';
  }
  if (subscription.is_renewing_soon) {
    return '<span class="chip chip--soon">Renewing Soon</span>';
  }
  return "";
}

function rowTemplate(sub, symbol) {
  const rowClasses = ["row"];
  if (!sub.is_active) rowClasses.push("row--paused");
  else if (sub.urgency === "renewing_soon") rowClasses.push("row--soon");
  else if (sub.urgency === "overdue") rowClasses.push("row--overdue");

  return `
    <tr class="${rowClasses.join(" ")}" data-id="${sub.id}">
      <td>
        <div class="service">
          <span class="service__name">${escapeHtml(sub.name)}</span>
          <span class="service__meta">${money(sub.yearly_cost, symbol)} / year</span>
        </div>
      </td>
      <td class="num mono">${money(sub.cost, symbol)}</td>
      <td><span class="chip chip--cycle">${titleCase(sub.billing_cycle)}</span></td>
      <td class="num mono">${money(sub.monthly_cost, symbol)}</td>
      <td>
        <div class="renewal">
          <span class="renewal__date">${prettyDate(sub.next_renewal_date)}</span>
          ${badge(sub) || `<span class="renewal__days">${escapeHtml(sub.renewal_label)}</span>`}
        </div>
      </td>
      <td class="cell--status">
        <label class="toggle" title="Pause to exclude this cost from the burn rate">
          <input class="toggle__input" type="checkbox" data-action="toggle"
                 data-id="${sub.id}" ${sub.is_active ? "checked" : ""}
                 aria-label="Toggle ${escapeHtml(sub.name)} active or paused" />
          <span class="toggle__track"><span class="toggle__thumb"></span></span>
          <span class="toggle__label">${sub.is_active ? "Active" : "Paused"}</span>
        </label>
      </td>
      <td class="num">
        <button class="icon-btn" data-action="delete" data-id="${sub.id}"
                title="Stop tracking ${escapeHtml(sub.name)}" aria-label="Delete">✕</button>
      </td>
    </tr>`;
}

export function renderTable(subscriptions, metrics) {
  const symbol = metrics.currency_symbol;
  tbody.innerHTML = subscriptions.map((sub) => rowTemplate(sub, symbol)).join("");

  emptyState.hidden = subscriptions.length > 0;
  countLabel.textContent =
    `${metrics.total_count} tracked · ${metrics.active_count} active · ${metrics.paused_count} paused`;
}

/** Wires row interactions once, using delegation so re-renders stay cheap. */
export function bindTableEvents({ onToggle, onDelete }) {
  tbody.addEventListener("change", (event) => {
    const input = event.target.closest('[data-action="toggle"]');
    if (!input) return;
    // Optimistic grey-out; the server response is still the source of truth.
    input.closest("tr")?.classList.toggle("row--paused", !input.checked);
    onToggle(input.dataset.id, input.checked ? "active" : "paused");
  });

  tbody.addEventListener("click", (event) => {
    const button = event.target.closest('[data-action="delete"]');
    if (!button) return;
    onDelete(button.dataset.id);
  });
}
