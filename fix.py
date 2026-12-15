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


def construire_js_strict() -> str:
    return """
// --- Gestionnaire STRICT Auto-évaluation (s'affiche UNIQUEMENT au clic sur Auto-évaluation) ---
(function initStrictAutoEvalManager() {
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

  const state = {
    isAutoEvalActive: false,
    selectedPath: QUIZ_MODULES[0].path,
    selectedLabel: QUIZ_MODULES[0].label,
    questionsByQuiz: {}
  };

  function defaultQuestionsFor(label) {
    return [
      {
        id: "q1",
        text: label + " - Question 1",
        type: "choix_multiple",
        options: ["Option A", "Option B", "Option C"],
        answer: "Option A"
      },
      {
        id: "q2",
        text: label + " - Question 2",
        type: "cliquer_glisser",
        options: ["Élément 1", "Élément 2"],
        answer: "Élément 1"
      },
      {
        id: "q3",
        text: label + " - Question 3",
        type: "table_correspondance",
        options: ["Paire 1", "Paire 2"],
        answer: "Paire 1"
      }
    ];
  }

  function extractQuestionsFromText(rawText) {
    const questions = [];
    // 1. Essayer JSON pur
    try {
      const parsed = JSON.parse(rawText);
      const arr = Array.isArray(parsed) ? parsed : (parsed.questions || parsed.quiz || []);
      if (Array.isArray(arr) && arr.length > 0) {
        arr.forEach((item, i) => {
          const title = item.question || item.text || item.intitule || item.title || item.q;
          if (title) {
            questions.push({
              id: item.id || ("q" + (i + 1)),
              text: String(title).trim(),
              type: item.type || "choix_multiple",
              options: item.options || item.choix || ["Option A", "Option B"],
              answer: item.answer || item.reponse || ""
            });
          }
        });
        if (questions.length > 0) return questions;
      }
    } catch (_) {}

    // 2. Essayer objets JS (question: "...", text: "...", intitule: "...")
    const regexProp = /(?:question|intitule|enonce|text)\\s*:\\s*["'`]([^"'`\\n]{4,220})["'`]/gi;
    let m;
    let idx = 1;
    while ((m = regexProp.exec(rawText)) !== null) {
      const clean = m[1].trim();
      if (!questions.some((q) => q.text === clean)) {
        questions.push({
          id: "q" + idx++,
          text: clean,
          type: "choix_multiple",
          options: ["Option A", "Option B", "Option C"],
          answer: "Option A"
        });
      }
    }
    return questions;
  }

  async function loadAllQuestionsForModule(moduleObj) {
    if (state.questionsByQuiz[moduleObj.path] && state.questionsByQuiz[moduleObj.path].length > 0) {
      return state.questionsByQuiz[moduleObj.path];
    }

    const candidates = [
      moduleObj.folder + "/questions.json",
      moduleObj.folder + "/quiz.json",
      moduleObj.folder + "/questions.js",
      moduleObj.folder + "/script.js",
      moduleObj.folder + "/app.js",
      moduleObj.path
    ];

    for (const url of candidates) {
      try {
        const resp = await fetch(url, { cache: "no-store" });
        if (!resp.ok) continue;
        const txt = await resp.text();

        if (url.endsWith(".html")) {
          const doc = new DOMParser().parseFromString(txt, "text/html");
          const domNodes = Array.from(
            doc.querySelectorAll("[data-question], .question-text, .question-item, .quiz-question, fieldset legend")
          );
          const domQuestions = domNodes
            .map((el, i) => {
              const t = (el.dataset.question || el.textContent || "").trim();
              if (!t) return null;
              return {
                id: "q" + (i + 1),
                text: t.slice(0, 180),
                type: el.dataset.type || "choix_multiple",
                options: ["Option A", "Option B"],
                answer: "Option A"
              };
            })
            .filter(Boolean);
          if (domQuestions.length > 0) {
            state.questionsByQuiz[moduleObj.path] = domQuestions;
            return domQuestions;
          }
        } else {
          const extracted = extractQuestionsFromText(txt);
          if (extracted.length > 0) {
            state.questionsByQuiz[moduleObj.path] = extracted;
            return extracted;
          }
        }
      } catch (_) {}
    }

    const fallback = defaultQuestionsFor(moduleObj.label);
    state.questionsByQuiz[moduleObj.path] = fallback;
    return fallback;
  }

  function findExactAutoEvalContainer() {
    // Chercher d'abord le titre ou bloc "Liens des Quiz & Édition des Questions" ou "Auto-évaluation"
    const allElements = Array.from(
      document.querySelectorAll("section, div, form, fieldset, article, main")
    );
    let best = null;
    let bestScore = 0;

    for (const el of allElements) {
      if (el.id === "autoEvalQuizPanel" || el.closest("#autoEvalQuizPanel")) continue;
      if (el.offsetParent === null) continue;

      // Éviter la barre latérale ou la barre de navigation globale
      const clsId = ((el.id || "") + " " + (el.className || "")).toLowerCase();
      if (/(sidebar|aside|navbar|menu-lateral|sidenav|right-panel|left-panel)/i.test(clsId)) {
        continue;
      }

      const txt = el.textContent || "";
      const hasQuizLinks = /liens?\\s+des?\\s+quiz|[ée]dition\\s+des?\\s+questions/i.test(txt);
      const hasAutoEval = /auto[\\s-]*[ée]valuation/i.test(txt);

      if (!hasQuizLinks && !hasAutoEval) continue;

      // Privilégier le conteneur le plus précis (pas tout le body)
      let score = 0;
      if (hasQuizLinks) score += 10;
      if (hasAutoEval) score += 5;
      if (/activ[ée]/i.test(txt) || /enregistrer/i.test(txt)) score += 3;
      if (txt.length < 2500) score += 4;

      if (score > bestScore) {
        best = el;
        bestScore = score;
      }
    }
    return best;
  }

  function buildPanel() {
    const panel = document.createElement("div");
    panel.id = "autoEvalQuizPanel";
    panel.style.cssText =
      "display:none;width:100%;max-width:100%;box-sizing:border-box;margin:12px 0;padding:14px;background:#f8fafc;border:1px solid #cbd5e1;border-radius:8px;clear:both;";

    panel.innerHTML = `
      <div style="display:flex;flex-wrap:wrap;align-items:center;gap:10px;margin-bottom:10px;">
        <label for="quizTargetSelect" style="font-weight:bold;color:#0f172a;">Quiz à gérer :</label>
        <select id="quizTargetSelect" style="padding:6px 10px;border:1px solid #94a3b8;border-radius:4px;background:#fff;color:#0f172a;min-width:220px;"></select>
        <button type="button" id="btnModifierModule1" style="padding:6px 14px;background:#0489B1;color:#fff;border:none;border-radius:4px;cursor:pointer;font-weight:bold;">
          Modifier
        </button>
      </div>

      <div id="quizQuestionsEditorBox" style="display:none;padding-top:10px;border-top:1px dashed #cbd5e1;">
        <div style="display:flex;flex-wrap:wrap;align-items:center;gap:10px;margin-bottom:8px;">
          <label for="questionListSelect" style="font-weight:bold;color:#0f172a;">Question :</label>
          <select id="questionListSelect" style="padding:6px 10px;border:1px solid #94a3b8;border-radius:4px;background:#fff;color:#0f172a;min-width:280px;max-width:100%;"></select>

          <label for="questionTypeSelect" style="font-weight:bold;color:#0f172a;">Type de question :</label>
          <select id="questionTypeSelect" style="padding:6px 10px;border:1px solid #94a3b8;border-radius:4px;background:#fff;color:#0f172a;"></select>
        </div>

        <div style="margin-bottom:10px;">
          <input type="text" id="questionTextInput" placeholder="Texte de la question sélectionnée..." style="width:100%;box-sizing:border-box;padding:7px 10px;border:1px solid #94a3b8;border-radius:4px;background:#fff;color:#0f172a;" />
        </div>

        <div style="display:flex;flex-wrap:wrap;align-items:center;gap:10px;">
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

  async function populateQuestions(panel, showEditor) {
    const quizSel = panel.querySelector("#quizTargetSelect");
    const qSel = panel.querySelector("#questionListSelect");
    const typeSel = panel.querySelector("#questionTypeSelect");
    const txtInp = panel.querySelector("#questionTextInput");
    const editorBox = panel.querySelector("#quizQuestionsEditorBox");
    const statusEl = panel.querySelector("#quizEditorStatus");

    const modObj = QUIZ_MODULES.find((m) => m.path === quizSel.value) || QUIZ_MODULES[0];
    state.selectedPath = modObj.path;
    state.selectedLabel = modObj.label;
    window.activeQuizFile = modObj.path;

    const questions = await loadAllQuestionsForModule(modObj);
    qSel.innerHTML = "";
    questions.forEach((q, idx) => {
      const opt = document.createElement("option");
      opt.value = q.id;
      opt.textContent = `${idx + 1}. ${q.text}`;
      qSel.appendChild(opt);
    });

    if (questions.length > 0) {
      qSel.value = questions[0].id;
      typeSel.value = questions[0].type || "choix_multiple";
      txtInp.value = questions[0].text;
    }

    if (showEditor) {
      editorBox.style.display = "block";
    }
    if (statusEl) {
      statusEl.textContent = `${questions.length} question(s) disponible(s) pour ${modObj.label}.`;
    }
  }

  function bindEvents(panel) {
    if (panel.dataset.boundStrict) return;
    panel.dataset.boundStrict = "1";

    const quizSel = panel.querySelector("#quizTargetSelect");
    const btnMod = panel.querySelector("#btnModifierModule1");
    const qSel = panel.querySelector("#questionListSelect");
    const typeSel = panel.querySelector("#questionTypeSelect");
    const txtInp = panel.querySelector("#questionTextInput");
    const btnApplyExport = panel.querySelector("#btnApplyExportQuiz");
    const statusEl = panel.querySelector("#quizEditorStatus");

    quizSel.addEventListener("change", () => populateQuestions(panel, true));
    btnMod.addEventListener("click", (e) => {
      e.preventDefault();
      populateQuestions(panel, true);
    });

    qSel.addEventListener("change", () => {
      const list = state.questionsByQuiz[state.selectedPath] || [];
      const item = list.find((q) => q.id === qSel.value);
      if (item) {
        typeSel.value = item.type || "choix_multiple";
        txtInp.value = item.text;
      }
    });

    typeSel.addEventListener("change", () => {
      const list = state.questionsByQuiz[state.selectedPath] || [];
      const item = list.find((q) => q.id === qSel.value);
      if (item) item.type = typeSel.value;
    });

    txtInp.addEventListener("input", () => {
      const list = state.questionsByQuiz[state.selectedPath] || [];
      const item = list.find((q) => q.id === qSel.value);
      if (item) {
        item.text = txtInp.value;
        const opt = qSel.options[qSel.selectedIndex];
        if (opt) opt.textContent = `${qSel.selectedIndex + 1}. ${txtInp.value}`;
      }
    });

    btnApplyExport.addEventListener("click", (e) => {
      e.preventDefault();
      const list = state.questionsByQuiz[state.selectedPath] || [];
      const item = list.find((q) => q.id === qSel.value);
      if (item) {
        item.text = txtInp.value;
        item.type = typeSel.value;
      }

      // 1. Appliquer immédiatement dans le quiz courant
      window.updatedQuizQuestions = {
        module: state.selectedLabel,
        path: state.selectedPath,
        questions: list
      };
      document.dispatchEvent(
        new CustomEvent("quizQuestionsApplied", { detail: window.updatedQuizQuestions })
      );

      // 2. Exporter ensuite le fichier JSON
      const jsonStr = JSON.stringify(window.updatedQuizQuestions, null, 2);
      const blob = new Blob([jsonStr], { type: "application/json;charset=utf-8" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `quiz_${state.selectedLabel.toLowerCase().replace(/[^a-z0-9]+/gi, "_")}.json`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);

      if (statusEl) {
        statusEl.textContent = `Modifications appliquées sur ${state.selectedLabel} et exportées en JSON.`;
      }
    });
  }

  function renderOnlyInsideAutoEval() {
    // Nettoyer tous les anciens résidus
    document.querySelectorAll("#quizModuleSelectorBar").forEach((el) => el.remove());

    let panel = document.getElementById("autoEvalQuizPanel");
    if (!panel) {
      panel = buildPanel();
    }
    bindEvents(panel);

    // Masquer tant que l'utilisateur n'a pas cliqué sur Auto-évaluation
    if (!state.isAutoEvalActive) {
      panel.style.display = "none";
      return;
    }

    const container = findExactAutoEvalContainer();
    if (container) {
      if (panel.parentNode !== container) {
        container.appendChild(panel);
      }
      panel.style.display = "block";
    } else {
      panel.style.display = "none";
    }
  }

  // Détecter le clic sur le bouton/onglet Auto-évaluation vs autres onglets du tableau de bord
  document.addEventListener(
    "click",
    (e) => {
      const clickable = e.target.closest("button, a, [role='tab'], li, .tab, .nav-item");
      if (!clickable || clickable.closest("#autoEvalQuizPanel")) return;

      const label = (clickable.textContent || "").trim();
      if (!label) return;

      if (/auto[\s-]*[ée]valuation/i.test(label)) {
        state.isAutoEvalActive = true;
        setTimeout(renderOnlyInsideAutoEval, 50);
      } else if (
        /(notes|absences|classes|cahier|tp|postes|accueil|tableau\s+de\s+bord|param[èe]tres|d[ée]connexion)/i.test(
          label
        )
      ) {
        state.isAutoEvalActive = false;
        renderOnlyInsideAutoEval();
      }
    },
    true
  );

  function init() {
    renderOnlyInsideAutoEval();
    if (document.body && !window.__strictAutoEvalObserver) {
      window.__strictAutoEvalObserver = true;
      const obs = new MutationObserver(() => renderOnlyInsideAutoEval());
      obs.observe(document.body, { childList: true, subtree: true });
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
"""


def clean_index_html(html_path: Path) -> None:
    if not html_path.exists():
        print(f"[ERREUR] index.html introuvable : {html_path}")
        return
    backup_file(html_path)
    content = html_path.read_text(encoding="utf-8", errors="replace")
    pat = re.compile(
        r'(?:<!--\s*[^-]*(?:quizModuleSelectorBar|autoEvalQuizPanel)[^-]*-->\s*|<!--\s*Sélecteur Quiz[^>]*-->\s*|<!--\s*Barre liste déroulante[^>]*-->\s*)?<div\s+id="(?:quizModuleSelectorBar|autoEvalQuizPanel)"[\s\S]*?</div>\s*',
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
    js_block = construire_js_strict().strip()

    pat_old = re.compile(
        r'(?:// --- [^\n]*(?:initQuizTargetSelector|initAutoEvalQuizManager|initStrictAutoEvalManager)[^\n]*\n)?\(function\s+(?:initQuizTargetSelector|initAutoEvalQuizManager|initStrictAutoEvalManager)\s*\(\)\s*\{[\s\S]*?\}\)\(\);',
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