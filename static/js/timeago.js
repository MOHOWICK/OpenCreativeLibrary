(() => {
  const units = [
    { unit: "year", seconds: 31536000 },
    { unit: "month", seconds: 2592000 },
    { unit: "week", seconds: 604800 },
    { unit: "day", seconds: 86400 },
    { unit: "hour", seconds: 3600 },
    { unit: "minute", seconds: 60 },
    { unit: "second", seconds: 1 },
  ];

  const lang = document.documentElement.lang || "ru";
  const rtf = new Intl.RelativeTimeFormat(lang, { numeric: "auto" });
  const dateFormatter = new Intl.DateTimeFormat(lang, {
    year: "numeric",
    month: "long",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
    timeZoneName: "short",
  });

  const formatTimeAgo = (diffSec) => {
    const absSec = Math.abs(diffSec);
    for (const { unit, seconds } of units) {
      if (absSec >= seconds || unit === "second") {
        const value = Math.round(diffSec / seconds);
        return rtf.format(-value, unit);
      }
    }
  };

  window.initTimeAgo = (root = document) => {
    const elements = root.querySelectorAll(".js-timeago");
    if (!elements.length) return;

    const now = Date.now();

    elements.forEach((el) => {
      const dateStr = el.getAttribute("datetime");
      if (!dateStr) return;

      const pastTime = Date.parse(dateStr);
      if (Number.isNaN(pastTime)) return;

      const diffSec = (now - pastTime) / 1000;
      el.textContent = formatTimeAgo(diffSec);

      const exactLocalDate = dateFormatter.format(pastTime);
      el.setAttribute("data-bs-title", exactLocalDate);

      if (typeof bootstrap !== "undefined" && bootstrap.Tooltip) {
        const tooltip = bootstrap.Tooltip.getOrCreateInstance(el);
        tooltip.setContent({ ".tooltip-inner": exactLocalDate });
      }
    });
  };

  window.initTimeAgo();
})();
