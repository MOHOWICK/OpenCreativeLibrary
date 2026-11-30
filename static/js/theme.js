(() => {
  const getStoredTheme = () => localStorage.getItem("theme") || "auto";
  const setStoredTheme = (theme) => localStorage.setItem("theme", theme);

  const applyTheme = (theme) => {
    const resolved =
      theme === "auto"
        ? window.matchMedia("(prefers-color-scheme: dark)").matches
          ? "dark"
          : "light"
        : theme;
    document.documentElement.setAttribute("data-bs-theme", resolved);
  };

  const updateUI = (theme) => {
    const buttons = document.querySelectorAll(
      "#theme-switcher-buttons [data-bs-theme-value]",
    );
    const headerIcon = document.getElementById("current-theme-icon");

    const iconMap = {
      light: "fa-sun",
      dark: "fa-moon",
      auto: "fa-circle-half-stroke",
    };

    if (headerIcon) {
      headerIcon.className = `fa-solid ${iconMap[theme] || "fa-circle-half-stroke"}`;
    }

    buttons.forEach((btn) => {
      const isActive = btn.getAttribute("data-bs-theme-value") === theme;
      const checkIcon = btn.querySelector(".theme-check-icon");

      if (isActive) {
        btn.classList.remove("btn-outline-secondary", "border-0", "text-body");
        btn.classList.add("btn-primary");
        if (checkIcon) checkIcon.classList.remove("d-none");
      } else {
        btn.classList.remove("btn-primary");
        btn.classList.add("btn-outline-secondary", "border-0", "text-body");
        if (checkIcon) checkIcon.classList.add("d-none");
      }
    });
  };

  updateUI(getStoredTheme());

  document.addEventListener("click", (e) => {
    const btn = e.target.closest(
      "#theme-switcher-buttons [data-bs-theme-value]",
    );
    if (!btn) return;

    const theme = btn.getAttribute("data-bs-theme-value");
    setStoredTheme(theme);
    applyTheme(theme);
    updateUI(theme);

    const modalEl = document.getElementById("themeModal");
    if (modalEl) {
      const modalInstance = bootstrap.Modal.getOrCreateInstance(modalEl);
      modalInstance.hide();
    }
  });

  window
    .matchMedia("(prefers-color-scheme: dark)")
    .addEventListener("change", () => {
      if (getStoredTheme() === "auto") {
        applyTheme("auto");
      }
    });
})();
