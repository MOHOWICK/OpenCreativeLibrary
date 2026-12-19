(() => {
  async function copyToClipboard(text) {
    if (!text) return false;

    if (navigator.clipboard && window.isSecureContext) {
      try {
        await navigator.clipboard.writeText(text);
        return true;
      } catch (err) {}
    }

    const textarea = document.createElement("textarea");
    textarea.value = text;
    textarea.style.position = "fixed";
    textarea.style.left = "-9999px";
    textarea.style.top = "0";
    document.body.appendChild(textarea);
    textarea.focus();
    textarea.select();

    try {
      return document.execCommand("copy");
    } catch (err) {
      return false;
    } finally {
      document.body.removeChild(textarea);
    }
  }

  // 1. Ленивый тултип при наведении на тег [[...]] (.prompt-tag)
  document.addEventListener("mouseover", (e) => {
    const tag = e.target.closest(".prompt-tag");
    if (!tag || tag.dataset.tooltipReady) return;

    tag.dataset.tooltipReady = "true";
    if (window.bootstrap) {
      bootstrap.Tooltip.getOrCreateInstance(tag, {
        title: "Копировать тег",
        placement: "top",
        trigger: "hover",
      }).show();
    }
  });

  // 2. Единый обработчик клика (теги + кнопки)
  document.addEventListener("click", async (e) => {
    // Клик по тегу [[...]] -> копируем + зелёная подсветка бейджа
    const tag = e.target.closest(".prompt-tag");
    if (tag) {
      const ok = await copyToClipboard(tag.textContent.trim());
      if (!ok) return;

      tag.classList.add("is-copied");
      clearTimeout(Number(tag.dataset.copyTimer));
      tag.dataset.copyTimer = setTimeout(() => {
        tag.classList.remove("is-copied");
      }, 1000);
      return;
    }

    // Клик по кнопке с [data-copy] -> копируем + меняем иконку
    const btn = e.target.closest("[data-copy], .copy-prompt-btn");
    if (!btn) return;

    const textToCopy = btn.dataset.copy ?? btn.dataset.prompt;
    const ok = await copyToClipboard(textToCopy);
    if (!ok) return;

    const icon = btn.querySelector("i");
    if (!icon) return;

    if (!btn.dataset.originalIcon) {
      btn.dataset.originalIcon = icon.className;
    }

    const colorClass = btn.dataset.copyColor || "";
    icon.className = `fa-solid fa-check ${colorClass}`.trim();

    clearTimeout(Number(btn.dataset.copyTimer));
    btn.dataset.copyTimer = setTimeout(() => {
      icon.className = btn.dataset.originalIcon;
    }, 1500);
  });
})();
