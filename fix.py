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


def construire_js_zone_autoeval() -> str:
    return """
// --- Placement du panneau uniquement dans la zone Auto-évaluation ---
(function initAutoEvalInsideZone() {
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
    selectedPath: QUIZ_MODULES[0].path,
    selectedLabel: QUIZ_MODULES[0].label,
    questionsByQuiz: {}
  };

  function defaultQuestionsFor(label) {
    return [
      { id: "q1", text: label + " - Question 1", type: "choix_multiple" },
      { id: "q2", text: label + " - Question 2", type: "cliquer_glisser" },
      { id: "q3", text: label + " - Question 3", type: "table_correspondance" }
    ];
  }

  function extractQuestions(rawText) {
    const list = [];
    try {
      const parsed = JSON.parse(rawText);
      const arr = Array.isArray(parsed) ? parsed : (parsed.questions || parsed.quiz || []);
      if (Array.isArray(arr)) {
        arr.forEach((item, i) => {
          const t = item.question || item.text || item.intitule || item.title || item.q;
          if (t) {
            list.push({
              id: item.id || ("q" + (i + 1)),
              text: String(t).trim(),
              type: item.type || "choix_multiple"
            });
          }
        });
        if (list.length > 0) return list;
      }
    } catch (_) {}

    const rx = /(?:question|intitule|enonce|text)\\s*:\\s*["'`]([^"'`\\n]{4,220})["'`]/gi;
    let m;
    let idx = 1;
    while ((m = rx.exec(rawText)) !== null) {
      const clean = m[1].trim();
      if (!list.some((q) => q.text === clean)) {
        list.push({ id: "q" + idx++, text: clean, type: "choix_multiple" });
      }
    }
    return list;
  }

  async function loadQuestions(modObj) {
    if (state.questionsByQuiz[modObj.path] && state.questionsByQuiz[modObj.path].length > 0) {
      return state.questionsByQuiz[modObj.path];
    }
    const urls = [
      modObj.folder + "/questions.json",
      modObj.folder + "/quiz.json",
      modObj.folder + "/questions.js",
      modObj.folder + "/script.js",
      modObj.folder + "/app.js",
      modObj.path
    ];
    for (const u of urls) {
      try {
        const res = await fetch(u, { cache: "no-store" });
        if (!res.ok) continue;
        const txt = await res.text();
        if (u.endsWith(".html")) {
          const doc = new DOMParser().parseFromString(txt, "text/html");
          const nodes = Array.from(
            doc.querySelectorAll("[data-question], .question-text, .question-item, .quiz-question, fieldset legend")
          );
          const qDom = nodes
            .map((el, i) => {
              const s = (el.dataset.question || el.textContent || "").trim();
              if (!s) return null;
              return { id: "q" + (i + 1), text: s.slice(0, 180), type: el.dataset.type || "choix_multiple" };
            })
            .filter(Boolean);
          if (qDom.length > 0) {
            state.questionsByQuiz[modObj.path] = qDom;
            return qDom;
          }
        } else {
          const qExt = extractQuestions(txt);
          if (qExt.length > 0) {
            state.questionsByQuiz[modObj.path] = qExt;
            return qExt;
          }
        }
      } catch (_) {}
    }
    const fb = defaultQuestionsFor(modObj.label);
    state.questionsByQuiz[modObj.path] = fb;
    return fb;
  }

  function isLoginShown() {
    return Array.from(document.querySelectorAll('input[type="password"]')).some(
      (el) => el.offsetParent !== null
    );
  }

  function findAutoEvalZone() {
    if (isLoginShown()) return null;

    const blocks = Array.from(document.querySelectorAll("section, div, form, fieldset, article"));
    let best = null;
    let bestScore = 0;

    for (const el of blocks) {
      if (el.id === "autoEvalQuizPanel" || el.closest("#autoEvalQuizPanel")) continue;
      if (el.offsetParent === null) continue;

      const meta = ((el.id || "") + " " + (el.className || "")).toLowerCase();
      if (/(sidebar|aside|navbar|sidenav|login|auth|modal|param|settings|dashboard)/i.test(meta)) {
        continue;
      }

      const txt = el.textContent || "";
      const hasQuizLinks = /liens?\\s+des?\\s+quiz|[ée]dition\\s+des?\\s+questions/i.test(txt);
      const hasEval = /auto[\\s-]*[ée]valuation/i.test(txt);
      if (!hasQuizLinks && !hasEval) continue;

      let score = 0;
      if (hasQuizLinks) score += 14;
      if (hasEval) score += 6;
      if (/activ[ée]/i.test(txt) || /enregistrer/i.test(txt)) score += 3;
      if (txt.length < 2500) score += 5;

      if (score > bestScore) {
        best = el;
        bestScore = score;
      }
    }
    return best;
  }

  function createPanel() {
    const div = document.createElement("div");
    div.id = "autoEvalQuizPanel";
    div.style.cssText =
      "display:none;width:100%;box-sizing:border-box;margin:12px 0;padding:14px;background:#f8fafc;border:1px solid #cbd5e1;border-radius:8px;clear:both;";

    div.innerHTML = `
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

    const quizSel = div.querySelector("#quizTargetSelect");
    QUIZ_MODULES.forEach((m) => {
      const opt = document.createElement("option");
      opt.value = m.path;
      opt.textContent = m.label;
      quizSel.appendChild(opt);
    });

    const typeSel = div.querySelector("#questionTypeSelect");
    QUESTION_TYPES.forEach((t) => {
      const opt = document.createElement("option");
      opt.value = t.value;
      opt.textContent = t.label;
      typeSel.appendChild(opt);
    });

    return div;
  }

  async function fillQuestions(panel, openEditor) {
    const quizSel = panel.querySelector("#quizTargetSelect");
    const qSel = panel.querySelector("#questionListSelect");
    const typeSel = panel.querySelector("#questionTypeSelect");
    const txtInp = panel.querySelector("#questionTextInput");
    const box = panel.querySelector("#quizQuestionsEditorBox");
    const status = panel.querySelector("#quizEditorStatus");

    const modObj = QUIZ_MODULES.find((m) => m.path === quizSel.value) || QUIZ_MODULES[0];
    state.selectedPath = modObj.path;
    state.selectedLabel = modObj.label;
    window.activeQuizFile = modObj.path;

    const list = await loadQuestions(modObj);
    qSel.innerHTML = "";
    list.forEach((q, i) => {
      const opt = document.createElement("option");
      opt.value = q.id;
      opt.textContent = `${i + 1}. ${q.text}`;
      qSel.appendChild(opt);
    });

    if (list.length > 0) {
      qSel.value = list[0].id;
      typeSel.value = list[0].type || "choix_multiple";
      txtInp.value = list[0].text;
    }
    if (openEditor) box.style.display = "block";
    if (status) status.textContent = `${list.length} question(s) chargée(s) pour ${modObj.label}.`;
  }

  function wirePanel(panel) {
    if (panel.dataset.wiredZone) return;
    panel.dataset.wiredZone = "1";

    const quizSel = panel.querySelector("#quizTargetSelect");
    const btnMod = panel.querySelector("#btnModifierModule1");
    const qSel = panel.querySelector("#questionListSelect");
    const typeSel = panel.querySelector("#questionTypeSelect");
    const txtInp = panel.querySelector("#questionTextInput");
    const btnExport = panel.querySelector("#btnApplyExportQuiz");
    const status = panel.querySelector("#quizEditorStatus");

    quizSel.addEventListener("change", () => fillQuestions(panel, true));
    btnMod.addEventListener("click", () => fillQuestions(panel, true));

    qSel.addEventListener("change", () => {
      const list = state.questionsByQuiz[state.selectedPath] || [];
      const q = list.find((item) => item.id === qSel.value);
      if (q) {
        typeSel.value = q.type || "choix_multiple";
        txtInp.value = q.text;
      }
    });

    typeSel.addEventListener("change", () => {
      const list = state.questionsByQuiz[state.selectedPath] || [];
      const q = list.find((item) => item.id === qSel.value);
      if (q) q.type = typeSel.value;
    });

    txtInp.addEventListener("input", () => {
      const list = state.questionsByQuiz[state.selectedPath] || [];
      const q = list.find((item) => item.id === qSel.value);
      if (q) {
        q.text = txtInp.value;
        const opt = qSel.options[qSel.selectedIndex];
        if (opt) opt.textContent = `${qSel.selectedIndex + 1}. ${txtInp.value}`;
      }
    });

    btnExport.addEventListener("click", () => {
      const list = state.questionsByQuiz[state.selectedPath] || [];
      const q = list.find((item) => item.id === qSel.value);
      if (q) {
        q.text = txtInp.value;
        q.type = typeSel.value;
      }

      window.updatedQuizQuestions = {
        module: state.selectedLabel,
        path: state.selectedPath,
        questions: list
      };
      document.dispatchEvent(new CustomEvent("quizQuestionsApplied", { detail: window.updatedQuizQuestions }));

      const blob = new Blob([JSON.stringify(window.updatedQuizQuestions, null, 2)], {
        type: "application/json;charset=utf-8"
      });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `quiz_${state.selectedLabel.toLowerCase().replace(/[^a-z0-9]+/gi, "_")}.json`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);

      if (status) status.textContent = `Appliqué sur ${state.selectedLabel} puis exporté en JSON.`;
    });
  }

  function refreshZone() {
    document.querySelectorAll("#quizModuleSelectorBar").forEach((el) => el.remove());

    let panel = document.getElementById("autoEvalQuizPanel");
    if (!panel) panel = createPanel();
    wirePanel(panel);

    const zone = findAutoEvalZone();
    if (!zone) {
      panel.style.display = "none";
      return;
    }
    if (panel.parentNode !== zone) zone.appendChild(panel);
    panel.style.display = "block";
  }

  document.addEventListener("DOMContentLoaded", refreshZone);
  window.addEventListener("load", refreshZone);
  window.addEventListener("hashchange", refreshZone);
  document.addEventListener("click", (e) => {
    if (e.target && e.target.closest && e.target.closest("#autoEvalQuizPanel")) return;
    setTimeout(refreshZone, 150);
  });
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
    js_block = construire_js_zone_autoeval().strip()

    pat_old = re.compile(
        r'(?:// --- [^\n]*(?:initQuizTargetSelector|initAutoEvalQuizManager|initStrictAutoEvalManager|initLightAutoEvalManager|initSafeAutoEvalManager|initFinalAutoEvalManager|initAutoEvalClean|initAutoEvalInsideZone)[^\n]*\n)?\(function\s+(?:initQuizTargetSelector|initAutoEvalQuizManager|initStrictAutoEvalManager|initLightAutoEvalManager|initSafeAutoEvalManager|initFinalAutoEvalManager|initAutoEvalClean|initAutoEvalInsideZone)\s*\(\)\s*\{[\s\S]*?\}\)\(\);',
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