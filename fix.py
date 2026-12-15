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
<!-- Barre liste déroulante des 4 quiz + bouton Modifier -->
<div id="quizModuleSelectorBar" class="quiz-module-bar" style="display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin:10px 0;padding:8px 12px;background:#f0f4f8;border:1px solid #cbd5e1;border-radius:6px;z-index:50;">
  <label for="quizTargetSelect" style="font-weight:bold;font-size:13px;color:#0f172a;">Quiz :</label>
  <select id="quizTargetSelect" style="padding:6px 10px;border-radius:4px;border:1px solid #94a3b8;background:#ffffff;color:#0f172a;font-weight:500;min-width:210px;">
    {options_html}
  </select>
  <button type="button" id="btnModifierModule1" class="btn btn-modifier-m1" style="padding:6px 14px;background:#0489B1;color:#ffffff;border:none;border-radius:4px;cursor:pointer;font-weight:bold;">
    Modifier
  </button>
</div>
"""


def construire_js_injection() -> str:
    return """
// --- Injection garantie de la liste des 4 quiz + bouton Modifier ---
(function initQuizTargetSelector() {
  const QUIZ_INDEX_TARGETS = [
    { label: "Module 1", path: "www/Module1/index.html" },
    { label: "Système d'exploitation", path: "www/Module2/systeme_ex/index.html" },
    { label: "Traitement de texte", path: "www/Module2/Word/index.html" },
    { label: "Tableur", path: "www/Module2/Excel/index.html" }
  ];

  function syncTarget(selectedPath, selectedLabel) {
    if (!selectedPath) return;
    window.activeQuizFile = selectedPath;
    window.activeQuizIndex = selectedPath;

    const linkInput = document.querySelector(
      'input[name*="quiz" i], input[id*="quiz" i], input[placeholder*="www/" i]'
    );
    if (linkInput && linkInput.type !== "hidden") {
      linkInput.value = selectedPath;
      linkInput.dispatchEvent(new Event("input", { bubbles: true }));
      linkInput.dispatchEvent(new Event("change", { bubbles: true }));
    }

    const accessLink = Array.from(document.querySelectorAll("a")).find((a) =>
      /acc[ée]der\\s+au\\s+quiz/i.test(a.textContent || "")
    );
    if (accessLink) {
      accessLink.setAttribute("href", selectedPath);
      if (selectedLabel) {
        accessLink.textContent = "Accéder au Quiz " + selectedLabel;
      }
    }

    if (window.appController && typeof window.appController.setActiveQuizFile === "function") {
      window.appController.setActiveQuizFile(selectedPath);
    }
  }

  function ensureBarInDOM() {
    if (!document.body) return;
    let bar = document.getElementById("quizModuleSelectorBar");
    if (!bar) {
      bar = document.createElement("div");
      bar.id = "quizModuleSelectorBar";
      bar.className = "quiz-module-bar";
      bar.style.cssText =
        "display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin:10px 0;padding:8px 12px;background:#f0f4f8;border:1px solid #cbd5e1;border-radius:6px;";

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

      const anchor =
        document.querySelector('[id*="module1" i], [class*="module1" i], [id*="quiz" i]') ||
        document.body.firstElementChild;
      if (anchor && anchor.parentNode) {
        anchor.parentNode.insertBefore(bar, anchor.nextSibling);
      } else {
        document.body.prepend(bar);
      }
    }

    const sel = document.getElementById("quizTargetSelect");
    const btnMod = document.getElementById("btnModifierModule1");

    if (sel && sel.options.length !== QUIZ_INDEX_TARGETS.length) {
      sel.innerHTML = "";
      QUIZ_INDEX_TARGETS.forEach((item) => {
        const opt = document.createElement("option");
        opt.value = item.path;
        opt.textContent = item.label;
        sel.appendChild(opt);
      });
      sel.selectedIndex = 0;
      syncTarget(sel.value, sel.options[0].textContent);
    }

    if (sel && !sel.dataset.boundQuizSelector) {
      sel.dataset.boundQuizSelector = "1";
      sel.addEventListener("change", () => {
        const chosenOpt = sel.options[sel.selectedIndex];
        syncTarget(sel.value, chosenOpt ? chosenOpt.textContent : "");
      });
    }

    if (btnMod && !btnMod.dataset.boundQuizModifier) {
      btnMod.dataset.boundQuizModifier = "1";
      btnMod.addEventListener(
        "click",
        (e) => {
          e.preventDefault();
          e.stopImmediatePropagation();
          const chosenOpt = sel && sel.options[sel.selectedIndex];
          const chosenPath = (sel && sel.value) || window.activeQuizFile || "www/Module1/index.html";
          const chosenLabel = chosenOpt ? chosenOpt.textContent : "Module 1";
          window.activeQuizFile = chosenPath;

          if (typeof window.openFullQuizEditor === "function") {
            window.openFullQuizEditor(chosenLabel, chosenPath);
          } else if (
            window.appController &&
            typeof window.appController.openQuizEditor === "function"
          ) {
            window.appController.openQuizEditor(chosenLabel, chosenPath);
          } else {
            alert("Modification du quiz : " + chosenLabel + " (" + chosenPath + ")");
          }
        },
        true
      );
    }
  }

  function startObserver() {
    ensureBarInDOM();
    if (document.body && !window.__quizBarObserverAttached) {
      window.__quizBarObserverAttached = true;
      const obs = new MutationObserver(() => ensureBarInDOM());
      obs.observe(document.body, { childList: true, subtree: true });
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", startObserver);
  } else {
    startObserver();
  }
  window.addEventListener("load", ensureBarInDOM);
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
        r'(?:<!--\s*Barre liste déroulante[^>]*-->\s*|<!--\s*Liste déroulante[^>]*-->\s*|<!--\s*Sélecteur de[^>]*-->\s*)?<div\s+id="quizModuleSelectorBar"[\s\S]*?</div>',
        re.IGNORECASE,
    )
    if pat_existant.search(content):
        content = pat_existant.sub(lambda _: bloc.strip(), content, count=1)
    else:
        m = re.search(
            r'(<(?:button|a)[^>]*>.*?(?:Accéder au Quiz|Module\s*1|module1|Quiz).*?</(?:button|a)>)',
            content,
            re.IGNORECASE | re.DOTALL,
        )
        if m:
            idx = m.end()
            content = content[:idx] + bloc + content[idx:]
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
    bloc_js = construire_js_injection()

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