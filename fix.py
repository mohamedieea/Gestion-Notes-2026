import re
import shutil
from pathlib import Path

PROJECT_DIR = Path(r"C:\Users\mohamed\Documents\GitHub\Gestion-Notes-2026")
INDEX_HTML = PROJECT_DIR / "index.html"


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


def backup_file(path: Path) -> None:
    if not path.exists():
        return
    bak = path.with_suffix(path.suffix + ".bak")
    if not bak.exists():
        shutil.copy2(path, bak)


def construire_js_complet() -> str:
    return """
// --- Gestionnaire Auto-évaluation : sélecteur 4 quiz + liste questions + types + export ---
(function initAutoEvalQuizManager() {
  const QUIZ_MODULES = [
    { label: "Module 1", path: "www/Module1/index.html" },
    { label: "Système d'exploitation", path: "www/Module2/systeme_ex/index.html" },
    { label: "Traitement de texte", path: "www/Module2/Word/index.html" },
    { label: "Tableur", path: "www/Module2/Excel/index.html" }
  ];

  const QUESTION_TYPES = [
    { value: "choix_multiple", label: "Choix multiple" },
    { value: "cliquer_glisser", label: "Cliquer-glisser" },
    { value: "table_correspondance", label: "Table de correspondance" }
  ];

  const state = {
    selectedPath: QUIZ_MODULES[0].path,
    selectedLabel: QUIZ_MODULES[0].label,
    questionsByQuiz: {}
  };

  function defaultQuestionsFor(label) {
    return [
      {
        id: "q1",
        text: label + " - Question 1 : Définir la notion principale",
        type: "choix_multiple",
        options: ["Option A", "Option B", "Option C"],
        answer: "Option A"
      },
      {
        id: "q2",
        text: label + " - Question 2 : Associer les éléments corrects",
        type: "cliquer_glisser",
        options: ["Élément 1", "Élément 2"],
        answer: "Élément 1"
      },
      {
        id: "q3",
        text: label + " - Question 3 : Mettre en correspondance colonnes A et B",
        type: "table_correspondance",
        options: ["Paire 1", "Paire 2"],
        answer: "Paire 1"
      }
    ];
  }

  function isVisible(el) {
    if (!el) return false;
    const st = getComputedStyle(el);
    return el.offsetParent !== null && st.display !== "none" && st.visibility !== "hidden";
  }

  function findAutoEvalZone() {
    const candidates = Array.from(
      document.querySelectorAll("section, div, form, fieldset, article")
    );
    let best = null;
    let bestScore = 0;

    for (const el of candidates) {
      if (el.id === "autoEvalQuizPanel" || el.closest("#autoEvalQuizPanel")) continue;
      if (el.id === "quizModuleSelectorBar" || el.closest("#quizModuleSelectorBar")) continue;
      if (!isVisible(el)) continue;

      const txt = (el.textContent || "");
      const hasAutoEval = /auto[\\s-]*[ée]valuation/i.test(txt);
      const hasQuizLinks = /liens?\\s+des?\\s+quiz|[ée]dition\\s+des?\\s+questions/i.test(txt);
      if (!hasAutoEval && !hasQuizLinks) continue;

      let score = 0;
      if (hasAutoEval) score += 6;
      if (hasQuizLinks) score += 4;
      if (/activ[ée]/i.test(txt) && /d[ée]sactiv[ée]/i.test(txt)) score += 2;
      if (/enregistrer/i.test(txt)) score += 2;
      if (el.querySelector("select, input, button")) score += 1;

      if (score > bestScore) {
        best = el;
        bestScore = score;
      }
    }
    return best;
  }

  async function loadQuestionsForModule(moduleObj) {
    if (state.questionsByQuiz[moduleObj.path]) {
      return state.questionsByQuiz[moduleObj.path];
    }
    try {
      const resp = await fetch(moduleObj.path, { cache: "no-store" });
      if (resp.ok) {
        const htmlText = await resp.text();
        const doc = new DOMParser().parseFromString(htmlText, "text/html");
        const found = Array.from(
          doc.querySelectorAll("[data-question], .question-item, .quiz-question, fieldset legend")
        )
          .map((node, idx) => {
            const rawText = (node.dataset.question || node.textContent || "").trim();
            if (!rawText) return null;
            return {
              id: "q" + (idx + 1),
              text: rawText.slice(0, 120),
              type: node.dataset.type || "choix_multiple",
              options: ["Option A", "Option B"],
              answer: "Option A"
            };
          })
          .filter(Boolean);

        if (found.length > 0) {
          state.questionsByQuiz[moduleObj.path] = found;
          return found;
        }
      }
    } catch (_) {
      // Fallback local si ouvert en file:// ou sans questions balisées
    }
    const fallback = defaultQuestionsFor(moduleObj.label);
    state.questionsByQuiz[moduleObj.path] = fallback;
    return fallback;
  }

  function buildPanel() {
    const panel = document.createElement("div");
    panel.id = "autoEvalQuizPanel";
    panel.style.cssText =
      "margin:10px 0;padding:12px;background:#f8fafc;border:1px solid #cbd5e1;border-radius:8px;display:none;";

    panel.innerHTML = `
      <div style="display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin-bottom:10px;">
        <label for="quizTargetSelect" style="font-weight:bold;color:#0f172a;">Quiz :</label>
        <select id="quizTargetSelect" style="padding:6px 10px;border:1px solid #94a3b8;border-radius:4px;background:#fff;color:#0f172a;min-width:210px;"></select>
        <button type="button" id="btnModifierModule1" style="padding:6px 14px;background:#0489B1;color:#fff;border:none;border-radius:4px;cursor:pointer;font-weight:bold;">
          Modifier
        </button>
      </div>

      <div id="quizQuestionsEditorBox" style="display:none;padding-top:10px;border-top:1px dashed #cbd5e1;">
        <div style="display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin-bottom:8px;">
          <label for="questionListSelect" style="font-weight:bold;color:#0f172a;">Questions du quiz :</label>
          <select id="questionListSelect" style="padding:6px 10px;border:1px solid #94a3b8;border-radius:4px;background:#fff;color:#0f172a;min-width:260px;"></select>

          <label for="questionTypeSelect" style="font-weight:bold;color:#0f172a;">Type :</label>
          <select id="questionTypeSelect" style="padding:6px 10px;border:1px solid #94a3b8;border-radius:4px;background:#fff;color:#0f172a;"></select>
        </div>

        <div style="margin-bottom:8px;">
          <input type="text" id="questionTextInput" placeholder="Intitulé de la question..." style="width:100%;box-sizing:border-box;padding:7px 10px;border:1px solid #94a3b8;border-radius:4px;background:#fff;color:#0f172a;" />
        </div>

        <div style="display:flex;flex-wrap:wrap;align-items:center;gap:8px;">
          <button type="button" id="btnApplyExportQuiz" style="padding:6px 14px;background:#0f766e;color:#fff;border:none;border-radius:4px;cursor:pointer;font-weight:bold;">
            Appliquer &amp; Exporter
          </button>
          <span id="quizEditorStatus" style="font-size:12px;color:#334155;"></span>
        </div>
      </div>
    `;

    const quizSel = panel.querySelector("#quizTargetSelect");
    QUIZ_MODULES.forEach((m) => {
      const opt = document.createElement("option");
      opt.value = m.path;
      opt.textContent = m.label;
      quizSel.appendChild(opt);
    });

    const typeSel = panel.querySelector("#questionTypeSelect");
    QUESTION_TYPES.forEach((t) => {
      const opt = document.createElement("option");
      opt.value = t.value;
      opt.textContent = t.label;
      typeSel.appendChild(opt);
    });

    return panel;
  }

  async function refreshQuestionsUI(panel, openEditorBox) {
    const quizSel = panel.querySelector("#quizTargetSelect");
    const qSel = panel.querySelector("#questionListSelect");
    const typeSel = panel.querySelector("#questionTypeSelect");
    const txtInp = panel.querySelector("#questionTextInput");
    const editorBox = panel.querySelector("#quizQuestionsEditorBox");
    const statusEl = panel.querySelector("#quizEditorStatus");

    const chosenPath = quizSel.value;
    const chosenLabel = quizSel.options[quizSel.selectedIndex]?.textContent || "Module 1";
    state.selectedPath = chosenPath;
    state.selectedLabel = chosenLabel;
    window.activeQuizFile = chosenPath;

    const questions = await loadQuestionsForModule({ label: chosenLabel, path: chosenPath });
    qSel.innerHTML = "";
    questions.forEach((q, idx) => {
      const opt = document.createElement("option");
      opt.value = q.id;
      opt.textContent = `${idx + 1}. ${q.text}`;
      qSel.appendChild(opt);
    });

    const currentQ = questions[0];
    if (currentQ) {
      qSel.value = currentQ.id;
      typeSel.value = currentQ.type;
      txtInp.value = currentQ.text;
    }

    if (openEditorBox) {
      editorBox.style.display = "block";
    }
    if (statusEl) {
      statusEl.textContent = `${questions.length} question(s) chargée(s) pour ${chosenLabel}.`;
    }
  }

  function bindPanelEvents(panel) {
    if (panel.dataset.bound) return;
    panel.dataset.bound = "1";

    const quizSel = panel.querySelector("#quizTargetSelect");
    const btnMod = panel.querySelector("#btnModifierModule1");
    const qSel = panel.querySelector("#questionListSelect");
    const typeSel = panel.querySelector("#questionTypeSelect");
    const txtInp = panel.querySelector("#questionTextInput");
    const btnApplyExport = panel.querySelector("#btnApplyExportQuiz");
    const statusEl = panel.querySelector("#quizEditorStatus");

    quizSel.addEventListener("change", () => {
      refreshQuestionsUI(panel, true);
    });

    btnMod.addEventListener("click", (e) => {
      e.preventDefault();
      refreshQuestionsUI(panel, true);
    });

    qSel.addEventListener("change", () => {
      const list = state.questionsByQuiz[state.selectedPath] || [];
      const found = list.find((item) => item.id === qSel.value);
      if (found) {
        typeSel.value = found.type;
        txtInp.value = found.text;
      }
    });

    typeSel.addEventListener("change", () => {
      const list = state.questionsByQuiz[state.selectedPath] || [];
      const found = list.find((item) => item.id === qSel.value);
      if (found) {
        found.type = typeSel.value;
      }
    });

    txtInp.addEventListener("input", () => {
      const list = state.questionsByQuiz[state.selectedPath] || [];
      const found = list.find((item) => item.id === qSel.value);
      if (found) {
        found.text = txtInp.value;
      }
    });

    btnApplyExport.addEventListener("click", (e) => {
      e.preventDefault();
      const list = state.questionsByQuiz[state.selectedPath] || [];
      const found = list.find((item) => item.id === qSel.value);
      if (found) {
        found.text = txtInp.value;
        found.type = typeSel.value;
      }

      // 1. Appliquer d'abord dans l'état global / fenêtre courante
      window.updatedQuizQuestions = {
        module: state.selectedLabel,
        path: state.selectedPath,
        questions: list
      };
      document.dispatchEvent(
        new CustomEvent("quizQuestionsApplied", { detail: window.updatedQuizQuestions })
      );

      // 2. Exporter ensuite le JSON mis à jour
      const payload = JSON.stringify(window.updatedQuizQuestions, null, 2);
      const blob = new Blob([payload], { type: "application/json;charset=utf-8" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `quiz_${state.selectedLabel.toLowerCase().replace(/[^a-z0-9]+/gi, "_")}.json`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);

      if (statusEl) {
        statusEl.textContent = `Appliqué sur ${state.selectedLabel} puis exporté en JSON.`;
      }
    });
  }

  function cleanupStrayBars() {
    document.querySelectorAll("#quizModuleSelectorBar").forEach((el) => el.remove());
    document.querySelectorAll("#autoEvalQuizPanel").forEach((el, idx) => {
      if (idx > 0) el.remove();
    });
  }

  function syncPlacement() {
    if (!document.body) return;
    cleanupStrayBars();

    let panel = document.getElementById("autoEvalQuizPanel");
    if (!panel) {
      panel = buildPanel();
    }
    bindPanelEvents(panel);

    const container = findAutoEvalZone();
    if (container) {
      panel.style.display = "block";
      if (panel.parentNode !== container) {
        container.appendChild(panel);
      }
    } else {
      panel.style.display = "none";
    }
  }

  function init() {
    syncPlacement();
    if (document.body && !window.__autoEvalManagerObserver) {
      window.__autoEvalManagerObserver = true;
      const obs = new MutationObserver(() => syncPlacement());
      obs.observe(document.body, { childList: true, subtree: true, attributes: true });
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
  window.addEventListener("load", syncPlacement);
})();
"""


def clean_index_html(html_path: Path) -> None:
    if not html_path.exists():
        print(f"[ERREUR] index.html introuvable : {html_path}")
        return
    backup_file(html_path)
    content = html_path.read_text(encoding="utf-8", errors="replace")
    pat = re.compile(
        r'(?:<!--\s*[^-]*quizModuleSelectorBar[^-]*-->\s*|<!--\s*Sélecteur Quiz[^>]*-->\s*|<!--\s*Barre liste déroulante[^>]*-->\s*)?<div\s+id="(?:quizModuleSelectorBar|autoEvalQuizPanel)"[\s\S]*?</div>\s*',
        re.IGNORECASE,
    )
    cleaned = pat.sub("", content)
    html_path.write_text(cleaned, encoding="utf-8")
    print(f"[OK] index.html nettoyé : {html_path}")


def patch_app_js(js_path: Path | None) -> None:
    if not js_path or not js_path.exists():
        print("[ERREUR] app.js introuvable.")
        return
    backup_file(js_path)
    content = js_path.read_text(encoding="utf-8", errors="replace")
    js_block = construire_js_complet().strip()

    pat_old = re.compile(
        r'(?:// --- [^\n]*(?:initQuizTargetSelector|initAutoEvalQuizManager)[^\n]*\n)?\(function\s+(?:initQuizTargetSelector|initAutoEvalQuizManager)\s*\(\)\s*\{[\s\S]*?\}\)\(\);',
        re.MULTILINE,
    )
    if pat_old.search(content):
        content = pat_old.sub(lambda _: js_block, content, count=1)
    else:
        content = content + "\n" + js_block

    js_path.write_text(content, encoding="utf-8")
    print(f"[OK] app.js mis à jour : {js_path}")


if __name__ == "__main__":
    clean_index_html(INDEX_HTML)
    patch_app_js(trouver_app_js(PROJECT_DIR))