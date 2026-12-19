(() => {
  // 1. Всплывающие подсказки (Bootstrap Tooltips) и фокус модалок
  function initTooltips() {
    document.querySelectorAll('[data-bs-toggle="tooltip"]').forEach((el) => {
      const tooltip = new bootstrap.Tooltip(el, { trigger: "hover" });

      if (!el.matches(".copy-code-tag")) {
        el.addEventListener("click", () => tooltip.hide());
      }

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

  // 3. Поиск, фильтры и сохранение состояния в sessionStorage
  function initSearchFilters() {
    const searchForm = document.getElementById("search-form");
    if (!searchForm) return;

    const storageScope =
      searchForm.dataset.storageKey || window.location.pathname;
    const STORAGE_KEY = `list_filters_${storageScope}`;
    const pathKey = window.location.pathname;

    document.addEventListener("click", (event) => {
      if (event.target.closest("[data-reset-filters]")) {
        sessionStorage.removeItem(STORAGE_KEY);
      }
    });

    if (window.location.search) {
      sessionStorage.setItem(STORAGE_KEY, window.location.search);
    } else {
      const savedSearch = sessionStorage.getItem(STORAGE_KEY);
      if (savedSearch) {
        const savedParams = new URLSearchParams(savedSearch);
        let isValid = true;

        savedParams.forEach((value, key) => {
          if (key === "page") return;
          const field = searchForm.querySelector(`[name="${CSS.escape(key)}"]`);
          if (!field) {
            isValid = false;
          } else if (field.tagName === "SELECT") {
            const optionExists = field.querySelector(
              `option[value="${CSS.escape(value)}"]`,
            );
            if (!optionExists) isValid = false;
          }
        });

        if (isValid) {
          window.location.replace(pathKey + savedSearch);
          return;
        }
        sessionStorage.removeItem(STORAGE_KEY);
      }
    }

    const cleanEmptyFields = (form) => {
      let hasActiveFilters = false;
      form.querySelectorAll("input[name], select[name]").forEach((el) => {
        const trimmed = el.value.trim();
        if (!trimmed) {
          el.disabled = true;
        } else {
          hasActiveFilters = true;
          if (el.tagName === "INPUT") el.value = trimmed;
        }
      });

      if (!hasActiveFilters) {
        sessionStorage.removeItem(STORAGE_KEY);
      }
    };

    searchForm.addEventListener("submit", () => cleanEmptyFields(searchForm));

    searchForm.querySelectorAll("select").forEach((select) => {
      select.addEventListener("change", () => {
        cleanEmptyFields(searchForm);
        searchForm.submit();
      });
    });

    window.addEventListener("pageshow", (event) => {
      if (event.persisted) {
        searchForm.querySelectorAll("[disabled]").forEach((el) => {
          el.disabled = false;
        });
      }
    });
  }

  // 4. Все горячие клавиши
  function initHotkeys() {
    const searchInput = document.getElementById("search-input");
    const shortcutsModalEl = document.getElementById("shortcutsModal");

    if (searchInput) {
      searchInput.addEventListener("keydown", (e) => {
        if (e.code === "Escape") searchInput.blur();
      });
    }

    // Обычные хоткеи (поиск по / и шпаргалка по ?)
    document.addEventListener("keydown", (e) => {
      const activeTag = document.activeElement?.tagName;
      const isTyping =
        ["INPUT", "TEXTAREA", "SELECT"].includes(activeTag) ||
        document.activeElement?.isContentEditable;

      if (isTyping || e.ctrlKey || e.metaKey || e.altKey) return;

      if (searchInput && e.code === "Slash" && !e.shiftKey) {
        e.preventDefault();
        searchInput.focus();
        searchInput.select();
      } else if (shortcutsModalEl && e.key === "?") {
        e.preventDefault();
        bootstrap.Modal.getOrCreateInstance(shortcutsModalEl).toggle();
      }
    });

    document.addEventListener(
      "keydown",
      (e) => {
        if ((e.ctrlKey || e.metaKey) && e.code === "KeyS") {
          const form = document.querySelector("form[data-hotkey-save]");
          if (form) {
            e.preventDefault();
            window.activeEasyMDE?.codemirror.save();
            form.requestSubmit();
          }
        }
      },
      true,
    );
  }

  initTooltips();
  initToasts();
  initSearchFilters();
  initHotkeys();
})();
