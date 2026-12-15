import re
import shutil
from pathlib import Path

PROJECT_DIR = Path(r"C:\Users\mohamed\Documents\GitHub\Gestion-Notes-2026")


def trouver_app_js(base_dir: Path) -> Path | None:
    candidats = [
        base_dir / "js" / "app.js",
        base_dir / "app.js",
        base_dir / "www" / "js" / "app.js",
    ]
    for c in candidats:
        if c.exists():
            return c
    for p in base_dir.rglob("app.js"):
        if ".bak" not in p.name:
            return p
    return None


def construire_bloc_quiz_admin() -> str:
    return """

/* ==================== SÉLECTEUR & ÉDITEUR QUIZ (TAB AUTO-ÉVALUATION UNIQUEMENT) ==================== */
(function initQuizSelectorInTabOnly() {
  const QUIZ_MODULES = [
    { label: "Module 1", path: "www/Module1/index.html", folder: "www/Module1" },
    { label: "Système d'exploitation", path: "www/Module2/systeme_ex/index.html", folder: "www/Module2/systeme_ex" },
    { label: "Traitement de texte", path: "www/Module2/Word/index.html", folder: "www/Module2/Word" },
    { label: "Tableur", path: "www/Module2/Excel/index.html", folder: "www/Module2/Excel" }
  ];

  const QUESTION_TYPES = [
    { value: "choix_multiple", label: "Choix multiple" },
    { value: "cliquer_glisser", label: "Cliquer-glisser" },
    { value: "table_correspondance", label: "Table de correspondance" }
  ];

  const cacheQuestions = {};
  let selectedPath = QUIZ_MODULES[0].path;
  let selectedLabel = QUIZ_MODULES[0].label;

  function cloneQuestions(list) {
    return (list || []).map((q, idx) => ({
      id: q.id || `q${idx + 1}`,
      text: String(q.text ?? ""),
      type: q.type || "choix_multiple",
      options: Array.isArray(q.options) ? [...q.options] : [],
      source: q.source || selectedPath
    }));
  }

  function fallbackQuestions(label) {
    return [
      { id: "q1", text: `${label} - Question 1`, type: "choix_multiple", options: [], source: "fallback" },
      { id: "q2", text: `${label} - Question 2`, type: "cliquer_glisser", options: [], source: "fallback" },
      { id: "q3", text: `${label} - Question 3`, type: "table_correspondance", options: [], source: "fallback" }
    ];
  }

  function detectTypeFromEl(el, text) {
    const attrType = (el.dataset && (el.dataset.type || el.dataset.questionType)) || "";
    if (attrType) return attrType;
    const low = `${el.className || ""} ${text || ""}`.toLowerCase();
    if (low.includes("drag") || low.includes("glisser") || low.includes("drop")) return "cliquer_glisser";
    if (low.includes("table") || low.includes("correspond") || el.querySelector("table")) return "table_correspondance";
    return "choix_multiple";
  }

  function parseQuestionsFromHtmlPage(htmlText, sourceUrl) {
    const doc = new DOMParser().parseFromString(htmlText, "text/html");
    const list = [];
    const seen = new Set();

    function addQuestion(rawText, el, optionsList) {
      const cleaned = String(rawText || "").replace(/\s+/g, " ").trim();
      if (!cleaned || cleaned.length < 3 || seen.has(cleaned)) return;
      seen.add(cleaned);
      list.push({
        id: (el && el.id) ? el.id : `q${list.length + 1}`,
        text: cleaned,
        type: el ? detectTypeFromEl(el, cleaned) : "choix_multiple",
        options: Array.isArray(optionsList) ? optionsList : [],
        source: sourceUrl
      });
    }

    const blockSelectors = [
      "[data-question]",
      ".question-card",
      ".question-box",
      ".question-item",
      ".quiz-question",
      ".question-block",
      ".question",
      "fieldset"
    ];

    for (const sel of blockSelectors) {
      const blocks = Array.from(doc.querySelectorAll(sel));
      for (const blk of blocks) {
        const titleNode = blk.querySelector(
          "legend, .question-title, .question-text, .question-enonce, .enonce, h2, h3, h4, p"
        );
        const textVal =
          (blk.dataset && blk.dataset.question) ||
          (titleNode ? titleNode.textContent : blk.textContent);
        const opts = Array.from(blk.querySelectorAll("label, li, .option, .choice, .choix"))
          .map((o) => o.textContent.replace(/\s+/g, " ").trim())
          .filter(Boolean);
        addQuestion(textVal, blk, opts);
      }
      if (list.length > 0) return list;
    }

    const inlineNodes = Array.from(
      doc.querySelectorAll("h1, h2, h3, h4, p, li, label, .titre-question, .q-text")
    );
    for (const node of inlineNodes) {
      const txt = node.textContent.replace(/\s+/g, " ").trim();
      if (txt.includes("?") || /^\s*(?:q(?:uestion)?\s*\d+|ex(?:ercice)?\s*\d+|\d+[\).\s:-])/i.test(txt)) {
        addQuestion(txt, node, []);
      }
    }

    if (list.length === 0) {
      Array.from(doc.querySelectorAll("h1, h2, h3, p")).forEach((node) => {
        const txt = node.textContent.replace(/\s+/g, " ").trim();
        if (txt.length >= 6 && txt.length <= 240) {
          addQuestion(txt, node, []);
        }
      });
    }

    return list;
  }

  async function fetchQuestionsDirectFromHtml(mod) {
    if (cacheQuestions[mod.path] && cacheQuestions[mod.path].length > 0) {
      return cacheQuestions[mod.path];
    }

    const htmlUrls = [
      mod.path,
      `${mod.folder}/index.html`,
      `./${mod.path}`
    ];

    for (const url of htmlUrls) {
      try {
        const res = await fetch(url, { cache: "no-store" });
        if (!res.ok) continue;
        const htmlText = await res.text();
        if (!htmlText || !htmlText.trim()) continue;
        const extracted = parseQuestionsFromHtmlPage(htmlText, url);
        if (extracted.length > 0) {
          cacheQuestions[mod.path] = extracted;
          return extracted;
        }
      } catch (_) {}
    }

    const fb = fallbackQuestions(mod.label);
    cacheQuestions[mod.path] = fb;
    return fb;
  }

  function syncEditedQuestionToStore(box) {
    const qSel = box.querySelector("#questionListSelect");
    const typeSel = box.querySelector("#questionTypeSelect");
    const txtInp = box.querySelector("#questionTextInput");
    if (!qSel || !typeSel || !txtInp) return null;

    const list = cacheQuestions[selectedPath] || [];
    const found = list.find((q) => String(q.id) === String(qSel.value));
    if (!found) return null;

    found.text = txtInp.value;
    found.type = typeSel.value;

    const opt = qSel.options[qSel.selectedIndex];
    if (opt) {
      opt.textContent = `${qSel.selectedIndex + 1}. ${found.text}`;
    }

    return found;
  }

  function ensureBoxInQuizAdminTab() {
    const tabSection = document.getElementById("tab-quiz-admin");
    if (!tabSection) return null;

    let box = document.getElementById("quiz-admin-selector-box");
    if (box) {
      if (box.parentNode !== tabSection) tabSection.appendChild(box);
      return box;
    }

    box = document.createElement("div");
    box.id = "quiz-admin-selector-box";
    box.className = "card";
    box.style.marginTop = "14px";
    box.innerHTML = `
      <div style="display:flex;flex-wrap:wrap;align-items:center;gap:10px;margin-bottom:10px;">
        <label for="quizTargetSelect" style="font-weight:700;">Quiz à gérer :</label>
        <select id="quizTargetSelect" class="ctk-select" style="min-width:220px;"></select>
        <button type="button" id="btnModifierModule1" class="btn-primary">Modifier</button>
      </div>

      <div id="quizQuestionsEditorBox" style="display:none;padding-top:12px;border-top:1px dashed #cbd5e1;">
        <div style="display:flex;flex-wrap:wrap;align-items:center;gap:10px;margin-bottom:10px;">
          <label for="questionListSelect" style="font-weight:700;">Question :</label>
          <select id="questionListSelect" class="ctk-select" style="min-width:260px;"></select>

          <label for="questionTypeSelect" style="font-weight:700;">Type de question :</label>
          <select id="questionTypeSelect" class="ctk-select"></select>
        </div>

        <div style="margin-bottom:10px;">
          <input type="text" id="questionTextInput" class="ctk-input" placeholder="Texte de la question sélectionnée..." style="width:100%;" />
        </div>

        <div style="display:flex;flex-wrap:wrap;align-items:center;gap:10px;">
          <button type="button" id="btnApplyExportQuiz" class="btn-secondary">Appliquer &amp; Exporter</button>
          <span id="quizEditorStatus" style="font-size:0.85rem;color:#334155;"></span>
        </div>
      </div>
    `;

    const quizSel = box.querySelector("#quizTargetSelect");
    QUIZ_MODULES.forEach((m) => {
      const opt = document.createElement("option");
      opt.value = m.path;
      opt.textContent = m.label;
      quizSel.appendChild(opt);
    });

    const typeSel = box.querySelector("#questionTypeSelect");
    QUESTION_TYPES.forEach((t) => {
      const opt = document.createElement("option");
      opt.value = t.value;
      opt.textContent = t.label;
      typeSel.appendChild(opt);
    });

    const lienInput = document.getElementById("qa-lien-quiz");
    if (lienInput && lienInput.value) {
      const matched = QUIZ_MODULES.find((m) => m.path === lienInput.value.trim());
      if (matched) quizSel.value = matched.path;
    }

    async function loadAndShowQuestions(openEditor) {
      const mod = QUIZ_MODULES.find((m) => m.path === quizSel.value) || QUIZ_MODULES[0];
      selectedPath = mod.path;
      selectedLabel = mod.label;
      window.activeQuizFile = mod.path;
      if (lienInput) lienInput.value = mod.path;

      const list = await fetchQuestionsDirectFromHtml(mod);
      const qSel = box.querySelector("#questionListSelect");
      const txtInp = box.querySelector("#questionTextInput");
      const editorPanel = box.querySelector("#quizQuestionsEditorBox");
      const statusEl = box.querySelector("#quizEditorStatus");

      qSel.innerHTML = "";
      list.forEach((q, idx) => {
        const opt = document.createElement("option");
        opt.value = q.id;
        opt.textContent = `${idx + 1}. ${q.text}`;
        qSel.appendChild(opt);
      });

      if (list.length > 0) {
        qSel.value = list[0].id;
        const validType = QUESTION_TYPES.some((t) => t.value === list[0].type)
          ? list[0].type
          : "choix_multiple";
        typeSel.value = validType;
        txtInp.value = list[0].text;
      }

      if (openEditor) editorPanel.style.display = "block";
      const srcInfo = list[0] && list[0].source ? ` depuis ${list[0].source}` : "";
      if (statusEl) {
        statusEl.textContent = `${list.length} question(s) chargée(s) — ${mod.label}${srcInfo}.`;
      }
    }

    quizSel.addEventListener("change", () => {
      loadAndShowQuestions(true);
    });

    box.querySelector("#btnModifierModule1").addEventListener("click", () => {
      loadAndShowQuestions(true);
    });

    box.querySelector("#questionListSelect").addEventListener("change", (e) => {
      const list = cacheQuestions[selectedPath] || [];
      const found = list.find((q) => String(q.id) === String(e.target.value));
      if (found) {
        const validType = QUESTION_TYPES.some((t) => t.value === found.type)
          ? found.type
          : "choix_multiple";
        typeSel.value = validType;
        box.querySelector("#questionTextInput").value = found.text;
      }
    });

    typeSel.addEventListener("change", () => {
      syncEditedQuestionToStore(box);
    });

    box.querySelector("#questionTextInput").addEventListener("input", () => {
      syncEditedQuestionToStore(box);
    });

    box.querySelector("#btnApplyExportQuiz").addEventListener("click", () => {
      const editedItem = syncEditedQuestionToStore(box);
      const currentList = cloneQuestions(cacheQuestions[selectedPath] || []);

      window.updatedQuizQuestions = {
        module: selectedLabel,
        path: selectedPath,
        updatedAt: new Date().toISOString(),
        questions: currentList
      };

      if (window.app && window.app.store) {
        window.app.store.state.quiz_questions_by_module =
          window.app.store.state.quiz_questions_by_module || {};
        window.app.store.state.quiz_questions_by_module[selectedPath] = currentList;
        if (typeof window.app.store.save === "function") {
          window.app.store.save();
        }
      }

      document.dispatchEvent(
        new CustomEvent("quizQuestionsApplied", { detail: window.updatedQuizQuestions })
      );

      const blob = new Blob([JSON.stringify(window.updatedQuizQuestions, null, 2)], {
        type: "application/json;charset=utf-8"
      });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `quiz_${selectedLabel.toLowerCase().replace(/[^a-z0-9]+/gi, "_")}.json`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);

      const statusEl = box.querySelector("#quizEditorStatus");
      if (statusEl) {
        const qLabel = editedItem ? `"${editedItem.text.slice(0, 45)}"` : selectedLabel;
        statusEl.textContent = `Appliqué (${qLabel}) et exporté (${currentList.length} question(s)).`;
      }
    });

    tabSection.appendChild(box);
    return box;
  }

  document.addEventListener("DOMContentLoaded", () => {
    ensureBoxInQuizAdminTab();
  });

  document.addEventListener("click", (e) => {
    const navBtn =
      e.target && e.target.closest ? e.target.closest('.nav-btn[data-tab="quiz-admin"]') : null;
    if (navBtn) {
      ensureBoxInQuizAdminTab();
    }
  });
})();
"""


def main() -> None:
    js_path = trouver_app_js(PROJECT_DIR)
    if not js_path or not js_path.exists():
        print("[ERREUR] app.js introuvable.")
        return

    bak_path = js_path.with_suffix(".js.bak_clean")
    if not bak_path.exists():
        shutil.copy2(js_path, bak_path)

    content = js_path.read_text(encoding="utf-8", errors="replace")
    pat = re.compile(
        r"\n*/\* ==================== SÉLECTEUR & ÉDITEUR QUIZ \(TAB AUTO-ÉVALUATION UNIQUEMENT\) ==================== \*/[\s\S]*$",
        re.MULTILINE,
    )
    content = pat.sub("", content)
    updated = content.rstrip() + construire_bloc_quiz_admin()
    js_path.write_text(updated, encoding="utf-8")
    print(f"[OK] app.js mis à jour : {js_path}")


if __name__ == "__main__":
    main()