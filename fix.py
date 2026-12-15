import re
import shutil
from pathlib import Path

PROJECT_DIR = Path(r"C:\Users\mohamed\Documents\GitHub\Gestion-Notes-2026")
INDEX_HTML = PROJECT_DIR / "index.html"

QUIZ_TARGETS = [
    {"label": "Module 1", "path": "www/Module1/index.html"},
    {"label": "Système d'exploitation", "path": "www/Module2/systeme_ex/index.html"},
    {"label": "Traitement de texte", "path": "www/Module2/Word/index.html"},
    {"label": "Tableur", "path": "www/Module2/Excel/index.html"},
]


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


def construire_html_barre() -> str:
    options_html = "\n    ".join(
        f'<option value="{t["path"]}">{t["label"]}</option>' for t in QUIZ_TARGETS
    )
    return f"""
<!-- Sélecteur Quiz (4 index.html) + bouton Modifier dans auto-évaluation -->
<div id="quizModuleSelectorBar" class="quiz-module-bar" style="display:inline-flex;flex-wrap:wrap;align-items:center;gap:8px;margin:8px 0;padding:8px 12px;background:#f0f4f8;border:1px solid #cbd5e1;border-radius:6px;">
  <label for="quizTargetSelect" style="font-weight:bold;font-size:13px;color:#0f172a;">Quiz :</label>
  <select id="quizTargetSelect" style="padding:6px 10px;border-radius:4px;border:1px solid #94a3b8;background:#ffffff;color:#0f172a;font-weight:500;min-width:210px;">
    {options_html}
  </select>
  <button type="button" id="btnModifierModule1" class="btn btn-modifier-m1" style="padding:6px 14px;background:#0489B1;color:#ffffff;border:none;border-radius:4px;cursor:pointer;font-weight:bold;">
    Modifier
  </button>
</div>
"""


def construire_js_autoeval() -> str:
    return """
// --- Placement exclusif dans auto-évaluation / propriétés quiz (hors accueil et marges) ---
(function initQuizTargetSelector() {
  const QUIZ_INDEX_TARGETS = [
    { label: "Module 1", path: "www/Module1/index.html" },
    { label: "Système d'exploitation", path: "www/Module2/systeme_ex/index.html" },
    { label: "Traitement de texte", path: "www/Module2/Word/index.html" },
    { label: "Tableur", path: "www/Module2/Excel/index.html" }
  ];

  function isVisible(el) {
    if (!el) return false;
    const st = getComputedStyle(el);
    return el.offsetParent !== null && st.display !== "none" && st.visibility !== "hidden";
  }

  function findAutoEvalContainer() {
    const nodes = Array.from(
      document.querySelectorAll("section, div, form, fieldset, article, td, tr")
    );
    let best = null;
    let bestScore = 0;

    for (const el of nodes) {
      if (el.id === "quizModuleSelectorBar" || el.closest("#quizModuleSelectorBar")) continue;
      if (!isVisible(el)) continue;

      const txt = (el.textContent || "");
      let score = 0;
      if (/auto[\\s-]*[ée]valuation/i.test(txt)) score += 5;
      if (/activ[ée]/i.test(txt) && /d[ée]sactiv[ée]/i.test(txt)) score += 3;
      if (/enregistrer/i.test(txt)) score += 2;
      if (/quiz\\s*[ée]dition|liens?\\s+des?\\s+quiz/i.test(txt)) score += 2;
      if (el.querySelector('input[type="checkbox"], input[type="radio"], select')) score += 1;

      if (score >= 4 && (!best || score >= bestScore)) {
        best = el;
        bestScore = score;
      }
    }
    return best;
  }

  function syncQuizSelection(selectedPath, selectedLabel) {
    if (!selectedPath) return;
    window.activeQuizFile = selectedPath;
    window.activeQuizIndex = selectedPath;
    window.selectedQuizModule = { label: selectedLabel, path: selectedPath };

    const inputs = Array.from(document.querySelectorAll("input"));
    const targetInput = inputs.find((inp) => {
      if (inp.type === "hidden" || inp.type === "password") return false;
      const hint = ((inp.id || "") + " " + (inp.name || "") + " " + (inp.placeholder || "")).toLowerCase();
      return hint.includes("quiz") || hint.includes("lien") || hint.includes("url") || hint.includes("www/");
    });
    if (targetInput) {
      targetInput.value = selectedPath;
      targetInput.dispatchEvent(new Event("input", { bubbles: true }));
      targetInput.dispatchEvent(new Event("change", { bubbles: true }));
    }

    if (typeof window.chargerConfigQuiz === "function") {
      window.chargerConfigQuiz(selectedPath, selectedLabel);
    } else if (window.appController && typeof window.appController.setActiveQuizFile === "function") {
      window.appController.setActiveQuizFile(selectedPath);
    }

    document.dispatchEvent(
      new CustomEvent("quizTargetChanged", {
        detail: { label: selectedLabel, path: selectedPath }
      })
    );
  }

  function populateSelect(sel) {
    if (!sel) return;
    const prevValue = sel.value;
    sel.innerHTML = "";
    QUIZ_INDEX_TARGETS.forEach((item) => {
      const opt = document.createElement("option");
      opt.value = item.path;
      opt.textContent = item.label;
      sel.appendChild(opt);
    });
    const matched = QUIZ_INDEX_TARGETS.some((t) => t.path === prevValue);
    sel.value = matched ? prevValue : QUIZ_INDEX_TARGETS[0].path;
    const curOpt = sel.options[sel.selectedIndex];
    syncQuizSelection(sel.value, curOpt ? curOpt.textContent : QUIZ_INDEX_TARGETS[0].label);
  }

  function attachEvents(sel, btnMod) {
    if (sel && !sel.dataset.boundQuizSelector) {
      sel.dataset.boundQuizSelector = "1";
      sel.addEventListener("change", () => {
        const opt = sel.options[sel.selectedIndex];
        syncQuizSelection(sel.value, opt ? opt.textContent : "");
      });
    }

    if (btnMod && !btnMod.dataset.boundQuizModifier) {
      btnMod.dataset.boundQuizModifier = "1";
      btnMod.addEventListener(
        "click",
        (e) => {
          e.preventDefault();
          e.stopImmediatePropagation();
          const opt = sel && sel.options[sel.selectedIndex];
          const chosenPath = (sel && sel.value) || window.activeQuizFile || QUIZ_INDEX_TARGETS[0].path;
          const chosenLabel = opt ? opt.textContent : QUIZ_INDEX_TARGETS[0].label;
          syncQuizSelection(chosenPath, chosenLabel);

          if (typeof window.openFullQuizEditor === "function") {
            window.openFullQuizEditor(chosenLabel, chosenPath);
          } else if (
            window.appController &&
            typeof window.appController.openQuizEditor === "function"
          ) {
            window.appController.openQuizEditor(chosenLabel, chosenPath);
          } else {
            alert("Édition du quiz : " + chosenLabel + " (" + chosenPath + ")");
          }
        },
        true
      );
    }
  }

  function removeDuplicates() {
    const allBars = Array.from(document.querySelectorAll("#quizModuleSelectorBar"));
    allBars.slice(1).forEach((dup) => dup.remove());
  }

  function placeSelectorInAutoEval() {
    if (!document.body) return;
    removeDuplicates();

    let bar = document.getElementById("quizModuleSelectorBar");
    if (!bar) {
      bar = document.createElement("div");
      bar.id = "quizModuleSelectorBar";
      bar.className = "quiz-module-bar";
      bar.style.cssText =
        "display:inline-flex;flex-wrap:wrap;align-items:center;gap:8px;margin:8px 0;padding:8px 12px;background:#f0f4f8;border:1px solid #cbd5e1;border-radius:6px;";

      const lbl = document.createElement("label");
      lbl.htmlFor = "quizTargetSelect";
      lbl.textContent = "Quiz :";
      lbl.style.cssText = "font-weight:bold;font-size:13px;color:#0f172a;";

      const sel = document.createElement("select");
      sel.id = "quizTargetSelect";
      sel.style.cssText =
        "padding:6px 10px;border-radius:4px;border:1px solid #94a3b8;background:#ffffff;color:#0f172a;font-weight:500;min-width:210px;";

      const btn = document.createElement("button");
      btn.type = "button";
      btn.id = "btnModifierModule1";
      btn.className = "btn btn-modifier-m1";
      btn.textContent = "Modifier";
      btn.style.cssText =
        "padding:6px 14px;background:#0489B1;color:#ffffff;border:none;border-radius:4px;cursor:pointer;font-weight:bold;";

      bar.appendChild(lbl);
      bar.appendChild(sel);
      bar.appendChild(btn);
    }

    const targetBox = findAutoEvalContainer();
    if (targetBox) {
      bar.style.display = "inline-flex";
      if (bar.parentNode !== targetBox) {
        targetBox.appendChild(bar);
      }
    } else {
      bar.style.display = "none";
    }

    const sel = document.getElementById("quizTargetSelect");
    const btnMod = document.getElementById("btnModifierModule1");
    if (sel && sel.options.length !== QUIZ_INDEX_TARGETS.length) {
      populateSelect(sel);
    }
    attachEvents(sel, btnMod);
  }

  function startObserver() {
    placeSelectorInAutoEval();
    if (document.body && !window.__quizAutoEvalObserverAttached) {
      window.__quizAutoEvalObserverAttached = true;
      const obs = new MutationObserver(() => placeSelectorInAutoEval());
      obs.observe(document.body, { childList: true, subtree: true, attributes: true });
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", startObserver);
  } else {
    startObserver();
  }
  window.addEventListener("load", placeSelectorInAutoEval);
})();
"""


def patch_index_html(html_path: Path) -> None:
    if not html_path.exists():
        print(f"[ERREUR] index.html introuvable : {html_path}")
        return

    backup_file(html_path)
    content = html_path.read_text(encoding="utf-8", errors="replace")
    bloc = construire_html_barre()

    pat_existant = re.compile(
        r'(?:<!--\s*Sélecteur Quiz[^>]*-->\s*|<!--\s*Barre liste déroulante[^>]*-->\s*|<!--\s*Liste déroulante[^>]*-->\s*|<!--\s*Sélecteur de[^>]*-->\s*)?<div\s+id="quizModuleSelectorBar"[\s\S]*?</div>',
        re.IGNORECASE,
    )
    if pat_existant.search(content):
        content = pat_existant.sub(lambda _: bloc.strip(), content, count=1)
    elif "</body>" in content:
        content = content.replace("</body>", bloc + "\n</body>", 1)
    else:
        content += "\n" + bloc

    html_path.write_text(content, encoding="utf-8")
    print(f"[OK] index.html mis à jour : {html_path}")


def patch_app_js(js_path: Path | None) -> None:
    if not js_path or not js_path.exists():
        print("[ERREUR] app.js introuvable.")
        return

    backup_file(js_path)
    content = js_path.read_text(encoding="utf-8", errors="replace")
    bloc_js = construire_js_autoeval()

    pat_js = re.compile(
        r'(?:// --- [^\n]*initQuizTargetSelector[^\n]*\n)?\(function\s+initQuizTargetSelector\s*\(\)\s*\{[\s\S]*?\}\)\(\);',
        re.MULTILINE,
    )
    if pat_js.search(content):
        content = pat_js.sub(lambda _: bloc_js.strip(), content, count=1)
    else:
        content = content + "\n" + bloc_js

    js_path.write_text(content, encoding="utf-8")
    print(f"[OK] app.js mis à jour : {js_path}")


if __name__ == "__main__":
    patch_index_html(INDEX_HTML)
    patch_app_js(trouver_app_js(PROJECT_DIR))