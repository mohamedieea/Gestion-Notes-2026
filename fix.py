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
      ...q,
      id: q.id || `q${idx + 1}`,
      text: String(q.text ?? ""),
      type: q.type || "choix_multiple",
      raw: q.raw !== undefined ? JSON.parse(JSON.stringify(q.raw)) : undefined
    }));
  }

  function fallbackQuestions(label) {
    return [
      { id: "q1", text: `${label} - Question 1`, type: "choix_multiple", raw: { source: "fallback" } },
      { id: "q2", text: `${label} - Question 2`, type: "cliquer_glisser", raw: { source: "fallback" } },
      { id: "q3", text: `${label} - Question 3`, type: "table_correspondance", raw: { source: "fallback" } }
    ];
  }

  function normalizeQuestionItem(item, idx, sourceUrl) {
    if (typeof item === "string") {
      return {
        id: `q${idx + 1}`,
        text: item.trim(),
        type: "choix_multiple",
        raw: { source: sourceUrl, value: item }
      };
    }
    if (!item || typeof item !== "object") return null;

    const textCandidate =
      item.question ??
      item.text ??
      item.intitule ??
      item.enonce ??
      item.title ??
      item.label ??
      item.q ??
      "";

    const cleanText = String(textCandidate).trim();
    if (!cleanText) return null;

    return {
      ...item,
      id: String(item.id ?? `q${idx + 1}`),
      text: cleanText,
      type: String(item.type ?? item.kind ?? "choix_multiple"),
      raw: item
    };
  }

  function extractArrayFromJsonLike(raw) {
    const trimmed = raw.trim();
    const withoutExport = trimmed
      .replace(/^\s*(?:export\s+)?(?:const|let|var)\s+[a-zA-Z0-9_$]+\s*=\s*/, "")
      .replace(/;\s*$/, "");

    const parsed = JSON.parse(withoutExport);
    if (Array.isArray(parsed)) return parsed;
    if (parsed && typeof parsed === "object") {
      for (const key of ["questions", "quiz", "items", "data", "exercices"]) {
        if (Array.isArray(parsed[key])) return parsed[key];
      }
    }
    return [];
  }

  function parseQuestionsText(raw, sourceUrl) {
    const out = [];

    try {
      const arr = extractArrayFromJsonLike(raw);
      arr.forEach((item, idx) => {
        const norm = normalizeQuestionItem(item, idx, sourceUrl);
        if (norm) out.push(norm);
      });
      if (out.length > 0) return out;
    } catch (_) {}

    const objBlockRx = /\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}/g;
    let objMatch;
    let idx = 0;
    while ((objMatch = objBlockRx.exec(raw)) !== null) {
      const block = objMatch[0];
      const qFieldMatch = block.match(
        /(?:question|text|intitule|enonce|title|q)\s*:\s*["'`]([^"'`\\r\\n]+)["'`]/i
      );
      if (qFieldMatch) {
        const typeMatch = block.match(/(?:type|kind)\s*:\s*["'`]([^"'`\\r\\n]+)["'`]/i);
        const idMatch = block.match(/\bid\s*:\s*["'`]?([^"'`,\s}]+)["'`]?/i);
        const textVal = qFieldMatch[1].trim();
        if (textVal && !out.some((existing) => existing.text === textVal)) {
          out.push({
            id: idMatch ? idMatch[1] : `q${++idx}`,
            text: textVal,
            type: typeMatch ? typeMatch[1] : "choix_multiple",
            rawBlock: block,
            source: sourceUrl
          });
        }
      }
    }
    if (out.length > 0) return out;

    const lineRx = /(?:question|intitule|enonce|text)\s*:\s*["'`]([^"'`\\r\\n]{3,300})["'`]/gi;
    let m;
    let i = 1;
    while ((m = lineRx.exec(raw)) !== null) {
      const clean = m[1].trim();
      if (!out.some((q) => q.text === clean)) {
        out.push({ id: `q${i++}`, text: clean, type: "choix_multiple", source: sourceUrl });
      }
    }
    return out;
  }

  function parseQuestionsHtml(htmlText, sourceUrl) {
    const doc = new DOMParser().parseFromString(htmlText, "text/html");
    const selectors = [
      "[data-question]",
      ".question-card",
      ".question-box",
      ".question-item",
      ".quiz-question",
      ".question-text",
      ".question",
      "fieldset"
    ];

    const seen = new Set();
    const list = [];

    for (const sel of selectors) {
      const nodes = Array.from(doc.querySelectorAll(sel));
      for (const el of nodes) {
        const headingEl = el.querySelector("legend, h2, h3, h4, .question-title, .question-text, .enonce");
        const rawText = (el.dataset.question || (headingEl ? headingEl.textContent : el.textContent) || "")
          .replace(/\s+/g, " ")
          .trim();
        if (!rawText || rawText.length < 3 || seen.has(rawText)) continue;
        seen.add(rawText);

        const options = Array.from(el.querySelectorAll("label, li, .option, .choice"))
          .map((optEl) => optEl.textContent.replace(/\s+/g, " ").trim())
          .filter(Boolean);

        list.push({
          id: el.id || `q${list.length + 1}`,
          text: rawText,
          type: el.dataset.type || "choix_multiple",
          options,
          source: sourceUrl
        });
      }
      if (list.length > 0) break;
    }

    return list;
  }

  async function fetchModuleQuestions(mod, forceReload) {
    if (!forceReload && cacheQuestions[mod.path] && cacheQuestions[mod.path].length > 0) {
      return cacheQuestions[mod.path];
    }

    const candidates = [
      `${mod.folder}/questions.json`,
      `${mod.folder}/quiz.json`,
      `${mod.folder}/data.json`,
      `${mod.folder}/questions.js`,
      `${mod.folder}/quiz.js`,
      `${mod.folder}/script.js`,
      `${mod.folder}/app.js`,
      mod.path
    ];

    for (const url of candidates) {
      try {
        const res = await fetch(url, { cache: "no-store" });
        if (!res.ok) continue;
        const txt = await res.text();
        if (!txt || !txt.trim()) continue;

        const parsed = url.endsWith(".html")
          ? parseQuestionsHtml(txt, url)
          : parseQuestionsText(txt, url);

        if (parsed.length > 0) {
          cacheQuestions[mod.path] = parsed;
          return parsed;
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
    const targetId = qSel.value;
    const found = list.find((q) => String(q.id) === String(targetId));
    if (!found) return null;

    found.text = txtInp.value;
    found.type = typeSel.value;
    if (found.raw && typeof found.raw === "object") {
      found.raw.question = found.text;
      found.raw.text = found.text;
      found.raw.type = found.type;
    }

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

      const list = await fetchModuleQuestions(mod, false);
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
      const srcLabel = list[0] && list[0].source ? ` (${list[0].source})` : "";
      if (statusEl) {
        statusEl.textContent = `${list.length} question(s) chargée(s) — ${mod.label}${srcLabel}.`;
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
        statusEl.textContent = `Modifications appliquées (${qLabel}) et JSON exporté (${currentList.length} question(s)).`;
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