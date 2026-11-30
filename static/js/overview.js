document.addEventListener("DOMContentLoaded", () => {
  // 1. Инициализация Bootstrap Tooltips для Avg Steps / Avg CFG
  if (typeof bootstrap !== "undefined" && bootstrap.Tooltip) {
    document.querySelectorAll('[data-bs-toggle="tooltip"]').forEach((el) => {
      new bootstrap.Tooltip(el);
    });
  }

  const rawData = document.getElementById("overview-chart-data");
  if (!rawData || typeof Chart === "undefined") return;

  const chartData = JSON.parse(rawData.textContent);
  const charts = [];

  function navigateWithFilter(paramName, value) {
    if (!chartData.libraryUrl || !value) return;
    const url = new URL(chartData.libraryUrl, window.location.origin);
    url.searchParams.set(paramName, value);
    window.location.href = url.toString();
  }

  function getThemePalette() {
    const isDark =
      document.documentElement.getAttribute("data-bs-theme") === "dark";
    return {
      text: isDark ? "#adb5bd" : "#495057",
      grid: isDark ? "rgba(255, 255, 255, 0.08)" : "rgba(0, 0, 0, 0.07)",
      tooltipBg: isDark ? "#212529" : "#ffffff",
      tooltipText: isDark ? "#f8f9fa" : "#212529",
      tooltipBorder: isDark
        ? "rgba(255, 255, 255, 0.15)"
        : "rgba(0, 0, 0, 0.12)",
      barColors: [
        "#3b82f6",
        "#10b981",
        "#06b6d4",
        "#8b5cf6",
        "#f59e0b",
        "#ec4899",
        "#6366f1",
        "#14b8a6",
        "#f97316",
        "#84cc16",
      ],
      lineColor: "#3b82f6",
      lineFill: isDark
        ? "rgba(59, 130, 246, 0.22)"
        : "rgba(59, 130, 246, 0.14)",
      aspectColors: ["#8b5cf6", "#06b6d4", "#f59e0b"],
      posTagColor: isDark ? "#34d399" : "#10b981",
      negTagColor: isDark ? "#f87171" : "#ef4444",
    };
  }

  let palette = getThemePalette();

  const commonTooltip = () => ({
    backgroundColor: palette.tooltipBg,
    titleColor: palette.tooltipText,
    bodyColor: palette.tooltipText,
    borderColor: palette.tooltipBorder,
    borderWidth: 1,
    padding: 10,
    cornerRadius: 8,
  });

  function createHorizontalBarChart(canvasId, datasetObj, colors, filterParam) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return;

    charts.push(
      new Chart(ctx, {
        type: "bar",
        data: {
          labels: datasetObj.labels,
          datasets: [
            {
              label: datasetObj.label,
              data: datasetObj.data,
              backgroundColor: colors,
              borderRadius: 5,
              maxBarThickness: 20,
              minBarLength: 6,
            },
          ],
        },
        options: {
          indexAxis: "y",
          responsive: true,
          maintainAspectRatio: false,
          onHover: (event, elements) => {
            if (event.native?.target) {
              event.native.target.style.cursor = elements.length
                ? "pointer"
                : "default";
            }
          },
          onClick: (event, elements) => {
            if (!elements.length) return;
            const index = elements[0].index;
            const clickedLabel = datasetObj.labels[index];
            navigateWithFilter(filterParam, clickedLabel);
          },
          plugins: {
            legend: { display: false },
            tooltip: commonTooltip(),
          },
          scales: {
            x: {
              beginAtZero: true,
              ticks: { color: palette.text, precision: 0 },
              grid: { color: palette.grid },
            },
            y: {
              ticks: { color: palette.text },
              grid: { display: false },
            },
          },
        },
      }),
    );
  }

  // 1. Топ-10 моделей (клик -> ?model=<name>)
  createHorizontalBarChart(
    "modelsChart",
    chartData.models,
    palette.barColors,
    "model",
  );

  // 2. Топ-10 позитивных тегов (клик -> ?q=<tag>)
  createHorizontalBarChart(
    "posTagsChart",
    chartData.posTags,
    palette.posTagColor,
    "q",
  );

  // 3. Топ-10 негативных тегов (клик -> ?q=<tag>)
  createHorizontalBarChart(
    "negTagsChart",
    chartData.negTags,
    palette.negTagColor,
    "q",
  );

  // 4. Активность за 15 дней (логарифмическая шкала для сглаживания пиков 1000+ vs 5-10)
  const activityCtx = document.getElementById("activityChart");
  if (activityCtx) {
    // Заменяем 0 на null (или 0.5, если нужна непрерывная линия без разрывов)
    const logData = chartData.activity.data.map((v) => (v > 0 ? v : 0.5));

    charts.push(
      new Chart(activityCtx, {
        type: "line",
        data: {
          labels: chartData.activity.labels,
          datasets: [
            {
              label: chartData.activity.label,
              data: logData,
              borderColor: palette.lineColor,
              backgroundColor: palette.lineFill,
              borderWidth: 2.5,
              fill: true,
              tension: 0.3,
              pointRadius: (ctx) => (ctx.raw >= 1 ? 4 : 0),
              pointHoverRadius: 6,
              pointBackgroundColor: palette.lineColor,
            },
          ],
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          interaction: {
            mode: "index",
            intersect: false,
          },
          plugins: {
            legend: { display: false },
            tooltip: {
              ...commonTooltip(),
              callbacks: {
                // В тултипе показываем реальное число (0 вместо 0.5)
                label: (ctx) => {
                  const realVal = chartData.activity.data[ctx.dataIndex];
                  return `${ctx.dataset.label}: ${realVal}`;
                },
              },
            },
          },
          scales: {
            y: {
              type: "logarithmic",
              min: 0.5,
              ticks: {
                color: palette.text,
                callback: function (value) {
                  if (value === 0.5) return "0";
                  return Number.isInteger(Math.log10(value)) ? value : "";
                },
              },
              grid: {
                color: (ctx) => {
                  const val = ctx.tick?.value;
                  if (val === 0.5 || Number.isInteger(Math.log10(val))) {
                    return palette.grid;
                  }
                  return "transparent";
                },
              },
            },
            x: {
              ticks: {
                color: palette.text,
                maxRotation: 0,
                autoSkip: false,
                callback: function (val, index) {
                  return index % 3 === 0 ? this.getLabelForValue(val) : "";
                },
              },
              grid: { display: false },
            },
          },
        },
      }),
    );
  }

  // 5. Кольцевой график ориентации
  const aspectCtx = document.getElementById("aspectChart");
  if (aspectCtx) {
    charts.push(
      new Chart(aspectCtx, {
        type: "doughnut",
        data: {
          labels: chartData.aspect.labels,
          datasets: [
            {
              data: chartData.aspect.data,
              backgroundColor: palette.aspectColors,
              borderWidth: 0,
              hoverOffset: 4,
            },
          ],
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          cutout: "68%",
          plugins: {
            legend: {
              position: "bottom",
              labels: {
                color: palette.text,
                usePointStyle: true,
                padding: 16,
              },
            },
            tooltip: commonTooltip(),
          },
        },
      }),
    );
  }

  // Автоперекраска при смене темы
  const observer = new MutationObserver(() => {
    palette = getThemePalette();
    charts.forEach((chart) => {
      if (chart.options.plugins?.tooltip) {
        Object.assign(chart.options.plugins.tooltip, commonTooltip());
      }
      if (chart.options.plugins?.legend?.labels) {
        chart.options.plugins.legend.labels.color = palette.text;
      }
      if (chart.options.scales?.x) {
        chart.options.scales.x.ticks.color = palette.text;
        if (chart.options.scales.x.grid)
          chart.options.scales.x.grid.color = palette.grid;
      }
      if (chart.options.scales?.y) {
        chart.options.scales.y.ticks.color = palette.text;
        if (chart.options.scales.y.grid)
          chart.options.scales.y.grid.color = palette.grid;
      }
      if (chart.config.type === "line") {
        chart.data.datasets[0].backgroundColor = palette.lineFill;
      }
      chart.update("none");
    });
  });

  observer.observe(document.documentElement, {
    attributes: true,
    attributeFilter: ["data-bs-theme"],
  });
});
