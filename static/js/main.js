(() => {
  // 1. Всплывающие подсказки (Bootstrap Tooltips) и фокус модалок
  function initTooltips() {
    document.querySelectorAll('[data-bs-toggle="tooltip"]').forEach((el) => {
      const tooltip = new bootstrap.Tooltip(el, { trigger: "hover" });
      el.addEventListener("focusin", (e) => {
        if (e.target.matches(":focus-visible")) tooltip.show();
      });
      el.addEventListener("focusout", () => tooltip.hide());
    });
    document.addEventListener("hide.bs.modal", (event) => {
      if (event.target.contains(document.activeElement)) {
        document.activeElement.blur();
      }
    });
  }
  // 2. Уведомления (Bootstrap Toasts)
  function initToasts() {
    const toastContainer = document.querySelector(".toast-container");
    document.querySelectorAll(".toast").forEach((toastEl, index) => {
      const toast = bootstrap.Toast.getOrCreateInstance(toastEl);
      setTimeout(() => toast.show(), index * 300);
      toastEl.addEventListener("hidden.bs.toast", () => {
        toastEl.remove();
        if (toastContainer && toastContainer.children.length === 0) {
          toastContainer.remove();
        }
      });
    });
  }
  // 3. Подтверждение отправки форм (data-confirm)
  function initConfirmations() {
    document.addEventListener("submit", (e) => {
      const form = e.target.closest("form[data-confirm]");
      if (form && !window.confirm(form.dataset.confirm)) {
        e.preventDefault();
      }
    });
  }
  initTooltips();
  initToasts();
  initConfirmations();
})();
