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

  function fallbackQuestions(label) {
    return [
      { id: "q1", text: `${label} - Question 1`, type: "choix_multiple" },
      { id: "q2", text: `${label} - Question 2`, type: "cliquer_glisser" },
      { id: "q3", text: `${label} - Question 3`, type: "table_correspondance" }
    ];
  }

  function parseQuestionsText(raw) {
    const out = [];
    try {
      const data = JSON.parse(raw);
      const arr = Array.isArray(data) ? data : (data.questions || data.quiz || []);
      if (Array.isArray(arr)) {
        arr.forEach((item, idx) => {
          const txt = item.question || item.text || item.intitule || item.title || item.q;
          if (txt) {
            out.push({
              id: item.id || `q${idx + 1}`,
              text: String(txt).trim(),
              type: item.type || "choix_multiple"
            });
          }
        });
        if (out.length > 0) return out;
      }
    } catch (_) {}

    const rx = /(?:question|intitule|enonce|text)\\s*:\\s*["'`]([^"'`\\n]{4,220})["'`]/gi;
    let match;
    let i = 1;
    while ((match = rx.exec(raw)) !== null) {
      const clean = match[1].trim();
      if (!out.some((q) => q.text === clean)) {
        out.push({ id: `q${i++}`, text: clean, type: "choix_multiple" });
      }
    }
    return out;
  }

  async function fetchModuleQuestions(mod) {
    if (cacheQuestions[mod.path] && cacheQuestions[mod.path].length > 0) {
      return cacheQuestions[mod.path];
    }

    const candidates = [
      `${mod.folder}/questions.json`,
      `${mod.folder}/quiz.json`,
      `${mod.folder}/questions.js`,
      `${mod.folder}/script.js`,
      `${mod.folder}/app.js`,
      mod.path
    ];

    for (const url of candidates) {
      try {
        const res = await fetch(url, { cache: "no-store" });
        if (!res.ok) continue;
        const txt = await res.text();
        if (url.endsWith(".html")) {
          const doc = new DOMParser().parseFromString(txt, "text/html");
          const els = Array.from(
            doc.querySelectorAll("[data-question], .question-text, .question-item, .quiz-question, fieldset legend")
          );
          const domList = els
            .map((el, idx) => {
              const t = (el.dataset.question || el.textContent || "").trim();
              if (!t) return null;
              return { id: `q${idx + 1}`, text: t.slice(0, 180), type: el.dataset.type || "choix_multiple" };
            })
            .filter(Boolean);
          if (domList.length > 0) {
            cacheQuestions[mod.path] = domList;
            return domList;
          }
        } else {
          const extracted = parseQuestionsText(txt);
          if (extracted.length > 0) {
            cacheQuestions[mod.path] = extracted;
            return extracted;
          }
        }
      } catch (_) {}
    }

    const fb = fallbackQuestions(mod.label);
    cacheQuestions[mod.path] = fb;
    return fb;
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

      const list = await fetchModuleQuestions(mod);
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
        typeSel.value = list[0].type || "choix_multiple";
        txtInp.value = list[0].text;
      }
      if (openEditor) editorPanel.style.display = "block";
      if (statusEl) statusEl.textContent = `${list.length} question(s) chargée(s) — ${mod.label}.`;
    }

    quizSel.addEventListener("change", () => {
      loadAndShowQuestions(true);
    });

    box.querySelector("#btnModifierModule1").addEventListener("click", () => {
      loadAndShowQuestions(true);
    });

    box.querySelector("#questionListSelect").addEventListener("change", (e) => {
      const list = cacheQuestions[selectedPath] || [];
      const found = list.find((q) => q.id === e.target.value);
      if (found) {
        typeSel.value = found.type || "choix_multiple";
        box.querySelector("#questionTextInput").value = found.text;
      }
    });

    typeSel.addEventListener("change", () => {
      const list = cacheQuestions[selectedPath] || [];
      const qId = box.querySelector("#questionListSelect").value;
      const found = list.find((q) => q.id === qId);
      if (found) found.type = typeSel.value;
    });

    box.querySelector("#questionTextInput").addEventListener("input", (e) => {
      const list = cacheQuestions[selectedPath] || [];
      const qSel = box.querySelector("#questionListSelect");
      const found = list.find((q) => q.id === qSel.value);
      if (found) {
        found.text = e.target.value;
        const opt = qSel.options[qSel.selectedIndex];
        if (opt) opt.textContent = `${qSel.selectedIndex + 1}. ${e.target.value}`;
      }
    });

    box.querySelector("#btnApplyExportQuiz").addEventListener("click", () => {
      const list = cacheQuestions[selectedPath] || [];
      const qSel = box.querySelector("#questionListSelect");
      const txtVal = box.querySelector("#questionTextInput").value;
      const found = list.find((q) => q.id === qSel.value);
      if (found) {
        found.text = txtVal;
        found.type = typeSel.value;
      }

      window.updatedQuizQuestions = {
        module: selectedLabel,
        path: selectedPath,
        questions: list
      };
      document.dispatchEvent(new CustomEvent("quizQuestionsApplied", { detail: window.updatedQuizQuestions }));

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
      if (statusEl) statusEl.textContent = `Appliqué et exporté (${selectedLabel}).`;
    });

    tabSection.appendChild(box);
    return box;
  }

  document.addEventListener("DOMContentLoaded", () => {
    ensureBoxInQuizAdminTab();
  });

  document.addEventListener("click", (e) => {
    const navBtn = e.target && e.target.closest ? e.target.closest('.nav-btn[data-tab="quiz-admin"]') : null;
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
        r'\n*/\* ==================== SÉLECTEUR & ÉDITEUR QUIZ \(TAB AUTO-ÉVALUATION UNIQUEMENT\) ==================== \*/[\s\S]*$',
        re.MULTILINE,
    )
    content = pat.sub("", content)
    updated = content.rstrip() + construire_bloc_quiz_admin()
    js_path.write_text(updated, encoding="utf-8")
    print(f"[OK] app.js mis à jour proprement : {js_path}")


if __name__ == "__main__":
    main()