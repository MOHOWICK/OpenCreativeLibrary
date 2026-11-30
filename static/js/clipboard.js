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

  document.addEventListener("click", async (e) => {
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
    icon.className = `fa-solid fa-check me-1 ${colorClass}`.trim();

    clearTimeout(Number(btn.dataset.copyTimer));
    btn.dataset.copyTimer = setTimeout(() => {
      icon.className = btn.dataset.originalIcon;
    }, 1500);
  });
})();
