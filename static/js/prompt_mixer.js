function noteFormMixer(initialCategory = "lifehack") {
  const PRESETS = {
    light: { chance: 20, min: 1.01, max: 1.15 },
    medium: { chance: 30, min: 1.1, max: 1.25 },
    heavy: { chance: 40, min: 1.2, max: 1.4 },
  };

  // Базовый комплект тегов-исключений (SD 1.5 / SDXL / Pony / Illustrious)
  const DEFAULT_IGNORE = {
    positive: [
      "masterpiece",
      "best quality",
      "very aesthetic",
      "absurdres",
      "newest",
      "highres",
      "8k",
      "4k",
      "ultra detailed",
      "score_9",
      "score_8_up",
      "score_7_up",
      "score_6_up",
      "source_anime",
      "1girl",
      "1boy",
      "solo",
    ].join(", "),
    negative: [
      "lowres",
      "bad anatomy",
      "bad hands",
      "text",
      "error",
      "missing fingers",
      "extra digit",
      "fewer digits",
      "cropped",
      "worst quality",
      "low quality",
      "normal quality",
      "jpeg artifacts",
      "signature",
      "watermark",
      "username",
      "blurry",
      "deformed",
      "nsfw",
    ].join(", "),
  };

  const loadCustomSettings = (field, defaults) => {
    try {
      const saved = JSON.parse(localStorage.getItem(`mixer_custom_${field}`));
      if (saved && typeof saved === "object") {
        return { ...defaults, ...saved };
      }
    } catch (_) {}
    return defaults;
  };

  return {
    category: initialCategory,

    settings: {
      positive: {
        ...loadCustomSettings("positive", { chance: 25, min: 1.05, max: 1.2 }),
        ignoreTags:
          localStorage.getItem("mixer_ignore_positive") ??
          DEFAULT_IGNORE.positive,
      },
      negative: {
        ...loadCustomSettings("negative", { chance: 20, min: 1.01, max: 1.15 }),
        ignoreTags:
          localStorage.getItem("mixer_ignore_negative") ??
          DEFAULT_IGNORE.negative,
      },
    },

    get isMix() {
      return this.category === "mix";
    },

    // Разбор текста на уникальные чистые теги и LoRA
    parsePrompt(rawText) {
      const seen = new Set();
      const tags = [];
      const loras = [];

      rawText.split(",").forEach((rawTag) => {
        const tag = rawTag.trim();
        if (!tag) return;

        // Сохраняем теги LoRA без изменения их весов
        if (tag.startsWith("<lora:") && tag.endsWith(">")) {
          const key = tag.toLowerCase();
          if (!seen.has(key)) {
            seen.add(key);
            loras.push(tag);
          }
          return;
        }

        // Двухэтапная очистка: сначала убираем скобки, затем старый вес
        const withoutBrackets = tag.replace(/^\(+|\)+$/g, "").trim();
        const cleanTag = withoutBrackets
          .replace(/:\s*\d+(?:\.\d+)?$/, "")
          .trim();

        if (!cleanTag) return;

        const key = cleanTag.toLowerCase();
        if (!seen.has(key)) {
          seen.add(key);
          tags.push(cleanTag);
        }
      });

      return { tags, loras };
    },

    // Собираем Set исключений и сохраняем изменения в localStorage
    getIgnoreSet(field) {
      const rawIgnore = this.settings[field].ignoreTags || "";
      localStorage.setItem(`mixer_ignore_${field}`, rawIgnore);

      const ignoreSet = new Set();
      rawIgnore.split(",").forEach((t) => {
        const clean = t
          .replace(/^\(+|\)+$/g, "")
          .replace(/:\s*\d+(?:\.\d+)?$/, "")
          .trim()
          .toLowerCase();
        if (clean) ignoreSet.add(clean);
      });
      return ignoreSet;
    },

    // Вернуть заводской список исключений для выбранного поля
    resetIgnoreDefaults(field) {
      this.settings[field].ignoreTags = DEFAULT_IGNORE[field];
      localStorage.removeItem(`mixer_ignore_${field}`);
    },

    // Пресеты применяют свои значения напрямую, не перезаписывая настройки для кнопки «Свой»
    applyPreset(field, presetKey) {
      if (!this.isMix) return;
      const preset = PRESETS[presetKey];
      if (!preset) return;

      this._runBoost(field, preset.chance, preset.min, preset.max);
    },

    // Кнопка «Свой» берет параметры из модалки и сохраняет их в localStorage
    applyCustomBoost(field) {
      if (!this.isMix) return;
      const cfg = this.settings[field];

      localStorage.setItem(
        `mixer_custom_${field}`,
        JSON.stringify({ chance: cfg.chance, min: cfg.min, max: cfg.max }),
      );

      this._runBoost(field, cfg.chance, cfg.min, cfg.max);
    },

    // Сбросить все веса к 1.0
    resetWeights(field) {
      if (!this.isMix) return;
      const textarea = this.$refs[field];
      if (!textarea) return;

      const { tags, loras } = this.parsePrompt(textarea.value);
      if (!tags.length && !loras.length) return;

      textarea.value = [...tags, ...loras].join(", ");
      textarea.dispatchEvent(new Event("input", { bubbles: true }));
    },

    _runBoost(field, rawChance, rawMin, rawMax) {
      const textarea = this.$refs[field];
      if (!textarea) return;

      const { tags, loras } = this.parsePrompt(textarea.value);
      if (!tags.length && !loras.length) return;

      const ignoreSet = this.getIgnoreSet(field);
      const chance = Math.max(0, Math.min(100, Number(rawChance) || 0)) / 100;
      const minW = Math.min(Number(rawMin) || 1.01, Number(rawMax) || 1.4);
      const maxW = Math.max(Number(rawMin) || 1.01, Number(rawMax) || 1.4);

      const processedTags = tags.map((tag) => {
        if (ignoreSet.has(tag.toLowerCase())) return tag;

        if (chance > 0 && Math.random() < chance) {
          const weight = (Math.random() * (maxW - minW) + minW).toFixed(2);
          return `(${tag}:${weight})`;
        }
        return tag;
      });

      textarea.value = [...processedTags, ...loras].join(", ");
      textarea.dispatchEvent(new Event("input", { bubbles: true }));
    },
  };
}
