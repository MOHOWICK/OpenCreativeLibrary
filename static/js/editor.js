(() => {
  const contentTextarea = document.querySelector('textarea[name="content"]');
  if (!contentTextarea) return;

  function escapeHtml(str) {
    return str
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  // 1. Функции действий (работают напрямую с CodeMirror)
  const addPromptWeight = (cm) => {
    const selected = cm.getSelection();
    if (selected) {
      const start = cm.getCursor("from");
      cm.replaceSelection(`(${selected}:1.1)`);
      cm.setSelection(
        { line: start.line, ch: start.ch + selected.length + 2 },
        { line: start.line, ch: start.ch + selected.length + 5 },
      );
    } else {
      const pos = cm.getCursor();
      cm.replaceSelection("(:1.1)");
      cm.setCursor({ line: pos.line, ch: pos.ch + 1 });
    }
    cm.focus();
  };

  const wrapCopyTag = (cm) => {
    const selected = cm.getSelection();
    if (selected) {
      cm.replaceSelection(`[[${selected}]]`);
    } else {
      const pos = cm.getCursor();
      cm.replaceSelection("[[]]");
      cm.setCursor({ line: pos.line, ch: pos.ch + 2 });
    }
    cm.focus();
  };

  const insertLoraTag = (cm) => {
    const pos = cm.getCursor();
    cm.replaceSelection("<lora:имя:1.0>");
    cm.setSelection(
      { line: pos.line, ch: pos.ch + 6 },
      { line: pos.line, ch: pos.ch + 9 },
    );
    cm.focus();
  };

  const insertWorkflowTemplate = (cm) => {
    const template = [
      "### ⚙️ Параметры генерации",
      "- **Чекпоинт:** ",
      "- **LoRA:** ",
      "- **Sampler / Scheduler:** `euler` / `normal`",
      "- **Steps / CFG:** `25` / `7.0`",
      "- **Разрешение:** `1024x1024`",
      "",
      "### 💡 Заметки и лайфхаки",
      "",
    ].join("\n");
    cm.replaceSelection(template);
    cm.focus();
  };

  const cleanPromptText = (cm) => {
    const selected = cm.getSelection();
    const targetText = selected || cm.getValue();

    const cleaned = targetText
      .replace(/\s+,/g, ",")
      .replace(/,+/g, ",")
      .replace(/,\s*/g, ", ")
      .replace(/[ \t]{2,}/g, " ")
      .replace(/,\s*$/gm, "")
      .trim();

    if (selected) {
      cm.replaceSelection(cleaned);
    } else {
      cm.setValue(cleaned);
    }
    cm.focus();
  };

  // 2. Инициализируем редактор
  const easyMDE = new EasyMDE({
    element: contentTextarea,
    spellChecker: false,
    minHeight: "260px",
    previewRender: function (plainText) {
      const html = this.parent.markdown(plainText);
      return html.replace(
        /(<code[^>]*>.*?<\/code>)|\[\[(.*?)\]\]/gs,
        (match, codeBlock, tagText) => {
          if (codeBlock) return codeBlock;
          return (
            `<span class="prompt-tag badge bg-info-subtle border border-info-subtle text-info-emphasis rounded-pill text-wrap text-start">` +
            `${escapeHtml(tagText)}` +
            `</span>`
          );
        },
      );
    },
    status: [
      {
        className: "lines",
        defaultValue: (el) => {
          el.innerHTML = "1";
        },
        onUpdate: (el) => {
          el.innerHTML = easyMDE.codemirror.lineCount();
        },
      },
      {
        className: "words",
        defaultValue: (el) => {
          el.innerHTML = "0";
        },
        onUpdate: (el) => {
          const text = easyMDE.value().trim();
          el.innerHTML = text ? text.split(/\s+/).length : 0;
        },
      },
    ],
    toolbar: [
      {
        name: "bold",
        action: EasyMDE.toggleBold,
        className: "fa-solid fa-bold",
        title: "Жирный",
      },
      {
        name: "italic",
        action: EasyMDE.toggleItalic,
        className: "fa-solid fa-italic",
        title: "Курсив",
      },
      {
        name: "strikethrough",
        action: EasyMDE.toggleStrikethrough,
        className: "fa-solid fa-strikethrough",
        title: "Зачёркнутый",
      },
      {
        name: "heading",
        action: EasyMDE.toggleHeadingSmaller,
        className: "fa-solid fa-heading",
        title: "Заголовок",
      },
      "|",
      {
        name: "code",
        action: EasyMDE.toggleCodeBlock,
        className: "fa-solid fa-code",
        title: "Блок кода / промпта",
      },
      {
        name: "quote",
        action: EasyMDE.toggleBlockquote,
        className: "fa-solid fa-quote-left",
        title: "Цитата",
      },
      {
        name: "unordered-list",
        action: EasyMDE.toggleUnorderedList,
        className: "fa-solid fa-list-ul",
        title: "Маркированный список",
      },
      {
        name: "ordered-list",
        action: EasyMDE.toggleOrderedList,
        className: "fa-solid fa-list-ol",
        title: "Нумерованный список",
      },
      "|",
      {
        name: "link",
        action: EasyMDE.drawLink,
        className: "fa-solid fa-link",
        title: "Вставить ссылку",
      },
      {
        name: "table",
        action: EasyMDE.drawTable,
        className: "fa-solid fa-table",
        title: "Вставить таблицу",
      },
      {
        name: "horizontal-rule",
        action: EasyMDE.drawHorizontalRule,
        className: "fa-solid fa-minus",
        title: "Разделительная линия",
      },
      // Custom функции
      "|",
      {
        name: "copy-tag",
        action: (editor) => wrapCopyTag(editor.codemirror),
        className: "fa-solid fa-tag text-primary",
        title: "Копируемый тег [[...]] (Alt+C)",
      },
      {
        name: "prompt-weight",
        action: (editor) => addPromptWeight(editor.codemirror),
        className: "fa-solid fa-scale-balanced text-primary",
        title: "Добавить вес тегу (Alt+W)",
      },
      {
        name: "insert-lora",
        action: (editor) => insertLoraTag(editor.codemirror),
        className: "fa-solid fa-cube text-primary",
        title: "Вставить тег LoRA (Alt+L)",
      },
      {
        name: "workflow-template",
        action: (editor) => insertWorkflowTemplate(editor.codemirror),
        className: "fa-solid fa-wand-magic-sparkles text-primary",
        title: "Вставить шаблон параметров (Alt+T)",
      },
      {
        name: "clean-prompt",
        action: (editor) => cleanPromptText(editor.codemirror),
        className: "fa-solid fa-broom text-primary",
        title: "Причесать промпт (Alt+F)",
      },
      "|",
      {
        name: "undo",
        action: EasyMDE.undo,
        className: "fa-solid fa-rotate-left no-disable",
        title: "Отменить",
      },
      {
        name: "redo",
        action: EasyMDE.redo,
        className: "fa-solid fa-rotate-right no-disable",
        title: "Повторить",
      },
      "|",
      {
        name: "preview",
        action: EasyMDE.togglePreview,
        className: "fa-solid fa-eye no-disable",
        title: "Предпросмотр",
      },
      {
        name: "side-by-side",
        action: EasyMDE.toggleSideBySide,
        className:
          "fa-solid fa-table-columns no-disable d-none d-md-inline-block",
        title: "Редактор и предпросмотр рядом",
      },
      {
        name: "fullscreen",
        action: EasyMDE.toggleFullScreen,
        className: "fa-solid fa-expand no-disable d-none d-md-inline-block",
        title: "На весь экран",
      },
      "|",
      {
        name: "guide",
        action: () => {
          const modalEl = document.getElementById("markdownGuideModal");
          if (modalEl && window.bootstrap) {
            bootstrap.Modal.getOrCreateInstance(modalEl).show();
          }
        },
        className: "fa-solid fa-circle-question",
        title: "Шпаргалка по редактору и Markdown",
      },
    ],
  });

  window.activeEasyMDE = easyMDE;

  window.addEventListener("keydown", (e) => {
    if (e.code === "F11") {
      e.preventDefault();
      easyMDE.toggleFullScreen();
      if (easyMDE.isFullScreenActive()) {
        setTimeout(() => {
          const cm = easyMDE.codemirror;
          cm.focus();
          cm.setCursor(cm.lineCount(), 0);
        }, 50);
      }
      return;
    }
  });

  // 3. Вешаем обработчик напрямую на внутренний инстанс CodeMirror
  easyMDE.codemirror.on("keydown", (cm, e) => {
    if (e.altKey && !e.ctrlKey && !e.shiftKey) {
      const actions = {
        KeyW: addPromptWeight, // Alt + W (Ц)
        KeyL: insertLoraTag, // Alt + L (Д)
        KeyT: insertWorkflowTemplate, // Alt + T (Е)
        KeyF: cleanPromptText, // Alt + F (А)
        KeyC: wrapCopyTag, // Alt + C (С)
      };

      const action = actions[e.code];
      if (action) {
        e.preventDefault();
        action(cm);
      }
    }
  });
})();
