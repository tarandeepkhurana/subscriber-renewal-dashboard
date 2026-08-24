/**
 * Onboarding entry form.
 *
 * Only cheap presentational guards live here (required fields). The
 * authoritative validation is Pydantic on the server, and its messages are
 * surfaced verbatim.
 */

const form = document.getElementById("subscription-form");
const errorBox = document.getElementById("form-error");
const submitBtn = document.getElementById("submit-btn");

function showError(message) {
  errorBox.textContent = message;
  errorBox.hidden = !message;
}

function markInvalid(fields = []) {
  form.querySelectorAll(".field__input").forEach((input) => {
    input.classList.toggle("is-invalid", fields.includes(input.name));
  });
}

function readForm() {
  const data = new FormData(form);
  return {
    name: String(data.get("name") ?? "").trim(),
    cost: String(data.get("cost") ?? "").trim(),
    billing_cycle: String(data.get("billing_cycle") ?? "monthly"),
    next_renewal_date: String(data.get("next_renewal_date") ?? ""),
  };
}

export function initEntryForm({ onSubmit }) {
  // Default the date-picker to today so the calendar opens somewhere useful.
  const today = new Date();
  const iso = new Date(today.getTime() - today.getTimezoneOffset() * 60000)
    .toISOString()
    .slice(0, 10);
  form.elements.next_renewal_date.value = iso;

  form.addEventListener("input", () => {
    showError("");
    markInvalid([]);
  });

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const values = readForm();

    const missing = Object.entries(values)
      .filter(([, value]) => value === "")
      .map(([field]) => field);

    if (missing.length) {
      markInvalid(missing);
      showError("Please fill in every field before submitting.");
      return;
    }

    submitBtn.disabled = true;
    try {
      await onSubmit({ ...values, cost: Number(values.cost) });
      form.reset();
      form.elements.next_renewal_date.value = iso;
      form.elements.name.focus();
      showError("");
      markInvalid([]);
    } catch (error) {
      showError(error.message);
    } finally {
      submitBtn.disabled = false;
    }
  });
}
