(() => {
  document.querySelectorAll('[data-bs-toggle="tooltip"]').forEach((el) => {
    bootstrap.Tooltip.getOrCreateInstance(el);
  });

  const toastContainer = document.querySelector(".toast-container");
  const toastElList = document.querySelectorAll(".toast");

  toastElList.forEach((toastEl, index) => {
    const toast = bootstrap.Toast.getOrCreateInstance(toastEl);

    setTimeout(() => {
      toast.show();
    }, index * 300);

    toastEl.addEventListener("hidden.bs.toast", () => {
      toastEl.remove();
      if (toastContainer && toastContainer.children.length === 0) {
        toastContainer.remove();
      }
    });
  });

  document.addEventListener("hide.bs.modal", (event) => {
    if (
      document.activeElement &&
      event.target.contains(document.activeElement)
    ) {
      document.activeElement.blur();
    }
  });
})();
