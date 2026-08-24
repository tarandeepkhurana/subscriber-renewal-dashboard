/**
 * Dashboard controller — fetches server state and hands it to the components.
 * It holds no business rules: every number it shows came from the API.
 */

import { api } from "./services/api.js";
import { initEntryForm } from "./components/entryForm.js";
import { renderMetrics } from "./components/metricsPanel.js";
import { bindTableEvents, renderTable } from "./components/subscriptionTable.js";

const toastEl = document.getElementById("toast");
let toastTimer = null;

function toast(message, variant = "success") {
  clearTimeout(toastTimer);
  toastEl.textContent = message;
  toastEl.className = `toast toast--${variant}`;
  toastEl.hidden = false;
  toastTimer = setTimeout(() => {
    toastEl.hidden = true;
  }, 2600);
}

/** Single refresh path: re-pull the server view and repaint everything. */
async function refresh({ animate = false } = {}) {
  const { metrics, subscriptions } = await api.getDashboard();
  renderMetrics(metrics, { animate });
  renderTable(subscriptions, metrics);
}

async function handleCreate(payload) {
  const created = await api.createSubscription(payload);
  await refresh({ animate: true });
  toast(`${created.name} is now being tracked.`);
}

async function handleToggle(id, status) {
  try {
    const updated = await api.setStatus(id, status);
    // Re-pull so the burn rate reflects the new state immediately.
    await refresh({ animate: true });
    toast(
      updated.is_active
        ? `${updated.name} resumed — cost is back in the burn rate.`
        : `${updated.name} paused — cost excluded from the burn rate.`,
    );
  } catch (error) {
    toast(error.message, "error");
    await refresh();
  }
}

async function handleDelete(id) {
  try {
    await api.deleteSubscription(id);
    await refresh({ animate: true });
    toast("Subscription removed.");
  } catch (error) {
    toast(error.message, "error");
  }
}

async function bootstrap() {
  initEntryForm({ onSubmit: handleCreate });
  bindTableEvents({ onToggle: handleToggle, onDelete: handleDelete });

  try {
    await refresh();
  } catch (error) {
    toast(`Could not load the dashboard: ${error.message}`, "error");
  }
}

bootstrap();
