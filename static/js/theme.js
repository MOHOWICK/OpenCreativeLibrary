(() => {
  const MODES = ["dark", "light", "auto"];

  const LABELS = {
    dark: "Тема: Тёмная",
    light: "Тема: Светлая",
    auto: "Тема: Как в системе",
  };

  const ICONS = {
    dark: "fa-moon",
    light: "fa-sun",
    auto: "fa-circle-half-stroke",
  };

  const getStoredTheme = () => {
    const saved = localStorage.getItem("theme");
    return MODES.includes(saved) ? saved : "auto";
  };

  const applyTheme = (mode) => {
    const resolved =
      mode === "auto"
        ? window.matchMedia("(prefers-color-scheme: dark)").matches
          ? "dark"
          : "light"
        : mode;

    document.documentElement.setAttribute("data-bs-theme", resolved);

    const metaTheme = document.querySelector('meta[name="theme-color"]');
    if (metaTheme) {
      metaTheme.setAttribute(
        "content",
        resolved === "dark" ? "#212529" : "#f8f9fa",
      );
    }

    const btn = document.getElementById("themeToggleBtn");
    const icon = document.getElementById("themeIcon");

    if (icon) {
      icon.className = `fa-solid ${ICONS[mode]}`;
    }
    if (btn) {
      btn.setAttribute("title", LABELS[mode]);
    }
  };

  const initTheme = () => {
    applyTheme(getStoredTheme());

    const btn = document.getElementById("themeToggleBtn");
    if (btn) {
      btn.addEventListener("click", () => {
        const current = getStoredTheme();
        const next = MODES[(MODES.indexOf(current) + 1) % MODES.length];
        localStorage.setItem("theme", next);
        applyTheme(next);
      });
    }
  };

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initTheme);
  } else {
    initTheme();
  }

  window
    .matchMedia("(prefers-color-scheme: dark)")
    .addEventListener("change", () => {
      if (getStoredTheme() === "auto") {
        applyTheme("auto");
      }
    });
})();
