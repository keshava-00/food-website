// Small UX helpers (quantity stepper + toast auto-hide)
(function () {
  // Quantity stepper for cart
  function bindQtyButtons() {
    document.querySelectorAll(".qty-btn").forEach((btn) => {
      btn.addEventListener("click", function () {
        const input = document.querySelector(
          'input[name="qty_' + this.dataset.id + '"]'
        );
        if (!input) return;
        const current = parseInt(input.value || "0", 10);
        const delta = this.dataset.action === "plus" ? 1 : -1;
        const next = Math.max(0, current + delta);
        input.value = String(next);
      });
    });
  }

  // Auto-hide toasts
  function bindToastAutoHide() {
    const toasts = document.querySelectorAll(".toast");
    toasts.forEach((t) => {
      // Keep it lightweight: hide after a short delay.
      setTimeout(() => {
        if (t && t.parentElement) t.parentElement.removeChild(t);
      }, 3200);
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", () => {
      bindQtyButtons();
      bindToastAutoHide();
    });
  } else {
    bindQtyButtons();
    bindToastAutoHide();
  }
})();

