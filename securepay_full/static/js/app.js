// Small frontend helper: confirms actions before submitting money forms.
document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll('form[action$="/transfer/"]').forEach((form) => {
    form.addEventListener("submit", (event) => {
      const recipient = form.querySelector('[name="recipient"]')?.value.trim();
      const amount = form.querySelector('[name="amount"]')?.value;
      if (!recipient || !amount || Number(amount) <= 0) {
        event.preventDefault();
        alert("Please enter a recipient and a valid amount.");
        return;
      }
      if (!confirm(`Send demo funds of £${Number(amount).toFixed(2)} to ${recipient}?`)) {
        event.preventDefault();
      }
    });
  });
});
