document.addEventListener("alpine:init", () => {
  Alpine.data("artworkGallery", ({ nextPage = null, totalPages = 1 } = {}) => ({
    // Состояние выделения и 18+
    selectedIds: [],
    revealedIds: [],
    coverId: null,

    // Состояние пагинации
    nextPage,
    totalPages,
    isLoading: false,
    msnry: null,

    init() {
      this.$nextTick(() => {
        if (this.$refs.grid && window.Masonry) {
          this.msnry = new window.Masonry(this.$refs.grid, {
            percentPosition: true,
            transitionDuration: "0.25s",
          });
        }
      });
      this.$watch("selectedIds", (ids) => {
        if (ids.length === 0) {
          this.coverId = null;
        } else if (!ids.includes(this.coverId)) {
          this.coverId = ids[0];
        }
      });
    },

    get selectedCount() {
      return this.selectedIds.length;
    },

    get hasMore() {
      return Boolean(this.nextPage && this.nextPage <= this.totalPages);
    },

    isRevealed(id) {
      return this.revealedIds.includes(String(id));
    },

    toggleReveal(id) {
      const strId = String(id);
      if (this.isRevealed(strId)) {
        this.revealedIds = this.revealedIds.filter((item) => item !== strId);
      } else {
        this.revealedIds.push(strId);
      }
    },

    toggleItem(id) {
      const strId = String(id);
      if (this.selectedIds.includes(strId)) {
        this.selectedIds = this.selectedIds.filter((item) => item !== strId);
      } else {
        this.selectedIds.push(strId);
      }
    },

    selectAll() {
      const checkboxes = this.$root.querySelectorAll(
        ".artwork-checkbox:not(:disabled)",
      );
      this.selectedIds = Array.from(checkboxes).map((cb) => cb.value);
    },

    clearAll() {
      this.selectedIds = [];
    },

    // Динамическая подгрузка следующей страницы
    async loadMore() {
      if (this.isLoading || !this.hasMore) return;
      this.isLoading = true;

      try {
        const url = new URL(window.location.href);
        url.searchParams.set("page", this.nextPage);

        const response = await fetch(url, {
          headers: { "X-Requested-With": "XMLHttpRequest" },
        });
        if (!response.ok) throw new Error(`HTTP ${response.status}`);

        const html = await response.text();
        const temp = document.createElement("div");
        temp.innerHTML = html.trim();
        const newItems = Array.from(temp.children);

        if (newItems.length > 0 && this.$refs.grid) {
          newItems.forEach((item) => this.$refs.grid.appendChild(item));

          // Обращаемся напрямую к сохраненному инстансу
          if (this.msnry) {
            this.msnry.appended(newItems);
            this.msnry.layout();
          }

          if (window.bootstrap?.Tooltip) {
            newItems.forEach((item) => {
              item
                .querySelectorAll('[data-bs-toggle="tooltip"]')
                .forEach((el) => {
                  new window.bootstrap.Tooltip(el);
                });
            });
          }
        }

        this.nextPage++;
      } catch (error) {
        console.error("Ошибка подгрузки артов:", error);
      } finally {
        this.isLoading = false;
      }
    },

    handleKeydown(e) {
      const tag = e.target.tagName.toLowerCase();
      const isTextInput =
        tag === "textarea" ||
        tag === "select" ||
        e.target.isContentEditable ||
        (tag === "input" &&
          !["checkbox", "radio", "button", "submit"].includes(e.target.type));

      if (isTextInput) return;

      // Esc — сбросить выделение и снять фокус с чекбокса
      if (e.key === "Escape" && this.selectedCount > 0) {
        e.preventDefault();
        this.clearAll();
        if (document.activeElement instanceof HTMLElement) {
          document.activeElement.blur();
        }
      }

      // Ctrl+A / Cmd+A — выделить все загруженные арты
      if (
        (e.ctrlKey || e.metaKey) &&
        !e.altKey &&
        !e.shiftKey &&
        e.code === "KeyA" &&
        !document.querySelector(".modal.show")
      ) {
        e.preventDefault();
        this.selectAll();
      }

      // Delete — нажать на кнопку удаления выбранных артов
      if (
        e.code === "Delete" &&
        !e.ctrlKey &&
        !e.metaKey &&
        !e.altKey &&
        this.selectedCount > 0 &&
        !document.querySelector(".modal.show")
      ) {
        e.preventDefault();
        this.$refs.deleteBtn?.click();
      }
    },
  }));
});
