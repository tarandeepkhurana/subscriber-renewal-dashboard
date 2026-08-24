/**
 * Thin HTTP client for the FastAPI backend.
 * The UI never computes money or dates — it only asks the server.
 */

const BASE_URL = "/api/v1";

async function request(path, options = {}) {
  const response = await fetch(`${BASE_URL}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });

  if (response.status === 204) return null;

  const payload = await response.json().catch(() => null);

  if (!response.ok) {
    const error = payload?.error ?? {};
    const details = (error.details ?? [])
      .map((d) => (d.field ? `${d.field}: ${d.message}` : d.message))
      .join(" · ");
    throw new Error(details || error.message || `Request failed (${response.status})`);
  }

  return payload;
}

export const api = {
  /** Metrics + enriched subscription rows in one round trip. */
  getDashboard: () => request("/dashboard"),

  createSubscription: (payload) =>
    request("/subscriptions", { method: "POST", body: JSON.stringify(payload) }),

  /** Omit `status` to let the server flip Active <-> Paused. */
  setStatus: (id, status = null) =>
    request(`/subscriptions/${id}/status`, {
      method: "PATCH",
      body: JSON.stringify({ status }),
    }),

  deleteSubscription: (id) => request(`/subscriptions/${id}`, { method: "DELETE" }),
};
