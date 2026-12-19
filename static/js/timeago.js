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

  const rtf = new Intl.RelativeTimeFormat("ru", { numeric: "auto" });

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
    });
  };

  window.initTimeAgo();
})();
