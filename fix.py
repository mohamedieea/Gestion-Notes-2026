import re
import shutil
from pathlib import Path

PROJECT_DIR = Path(r"C:\Users\mohamed\Documents\GitHub\Gestion-Notes-2026")
INDEX_HTML = PROJECT_DIR / "index.html"
WWW_DIR = PROJECT_DIR / "www"

QUIZ_OPTIONS = [
    ("Module 1", "www/Module1/index.html"),
    ("Système d'exploitation", "www/Module2/systeme_ex/index.html"),
    ("Traitement de texte", "www/Module2/Word/index.html"),
    ("Tableur", "www/Module2/Excel/index.html"),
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
    bak = path.with_suffix(path.suffix + ".bak")
    if not bak.exists():
        shutil.copy2(path, bak)


def construire_html() -> str:
    opts = "\n    ".join(
        f'<option value="{path}">{label}</option>' for label, path in QUIZ_OPTIONS
    )
    return f"""
<!-- Liste déroulante des 4 quiz (index.html) + bouton Modifier -->
<div id="quizModuleSelectorBar" class="quiz-module-bar" style="display:inline-flex;flex-wrap:wrap;align-items:center;gap:8px;margin:8px 0;padding:6px 10px;background:#f0f4f8;border:1px solid #cbd5e1;border-radius:6px;">
  <label for="quizTargetSelect" style="font-weight:bold;font-size:13px;">Quiz :</label>
  <select id="quizTargetSelect" style="padding:5px 10px;border-radius:4px;border:1px solid #94a3b8;background:#fff;font-weight:500;">
    {opts}
  </select>
  <button type="button" id="btnModifierModule1" class="btn btn-modifier-m1" style="padding:5px 12px;background:#0489B1;color:#fff;border:none;border-radius:4px;cursor:pointer;font-weight:bold;">
    Modifier
  </button>
</div>
"""


def construire_js() -> str:
    return """
// --- Liste déroulante stricte des 4 quiz (index.html) + bouton Modifier ---
(function initQuizTargetSelector() {
  const QUIZ_INDEX_TARGETS = [
    { label: "Module 1", path: "www/Module1/index.html" },
    { label: "Système d'exploitation", path: "www/Module2/systeme_ex/index.html" },
    { label: "Traitement de texte", path: "www/Module2/Word/index.html" },
    { label: "Tableur", path: "www/Module2/Excel/index.html" }
  ];

  function syncQuizLinkAndInput(selectedPath, selectedLabel) {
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

  function populateSelect() {
    const sel = document.getElementById("quizTargetSelect");
    if (!sel) return;

    sel.innerHTML = "";
    QUIZ_INDEX_TARGETS.forEach((item) => {
      const opt = document.createElement("option");
      opt.value = item.path;
      opt.textContent = item.label;
      sel.appendChild(opt);
    });

    if (sel.options.length > 0) {
      sel.selectedIndex = 0;
      syncQuizLinkAndInput(sel.value, sel.options[0].textContent || "Module 1");
    }
  }

  function bindSelectorEvents() {
    const sel = document.getElementById("quizTargetSelect");
    const btnMod = document.getElementById("btnModifierModule1");

    if (sel && !sel.dataset.boundQuizSelector) {
      sel.dataset.boundQuizSelector = "1";
      sel.addEventListener("change", () => {
        const chosenPath = sel.value;
        const chosenLabel =
          sel.options[sel.selectedIndex] ? sel.options[sel.selectedIndex].textContent : "";
        syncQuizLinkAndInput(chosenPath, chosenLabel);
      });
    }

    if (btnMod && !btnMod.dataset.boundQuizModifier) {
      btnMod.dataset.boundQuizModifier = "1";
      btnMod.addEventListener("click", (e) => {
        e.preventDefault();
        e.stopImmediatePropagation();
        const chosenPath = (sel && sel.value) || window.activeQuizFile || "www/Module1/index.html";
        const chosenLabel =
          sel && sel.options[sel.selectedIndex]
            ? sel.options[sel.selectedIndex].textContent
            : "Module 1";
        window.activeQuizFile = chosenPath;

        if (typeof window.openFullQuizEditor === "function") {
          window.openFullQuizEditor(chosenLabel, chosenPath);
        } else if (window.appController && typeof window.appController.openQuizEditor === "function") {
          window.appController.openQuizEditor(chosenLabel, chosenPath);
        } else {
          alert("Modification du quiz : " + chosenLabel + " (" + chosenPath + ")");
        }
      }, true);
    }
  }

  function initAll() {
    populateSelect();
    bindSelectorEvents();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initAll);
  } else {
    initAll();
  }
})();
"""


def patch_index_html(html_path: Path) -> None:
    if not html_path.exists():
        print(f"[ERREUR] index.html introuvable : {html_path}")
        return

    backup_file(html_path)
    content = html_path.read_text(encoding="utf-8", errors="replace")
    bloc = construire_html()

    pat_existant = re.compile(
        r'(?:<!--\s*Liste déroulante[^>]*-->\s*|<!--\s*Sélecteur de[^>]*-->\s*)?<div\s+id="quizModuleSelectorBar"[\s\S]*?</div>',
        re.IGNORECASE,
    )
    if pat_existant.search(content):
        content = pat_existant.sub(bloc.strip(), content, count=1)
        html_path.write_text(content, encoding="utf-8")
        print(f"[OK] Liste des 4 quiz mise à jour dans {html_path}")
        return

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
    print(f"[OK] Liste des 4 quiz insérée dans {html_path}")


def patch_app_js(js_path: Path | None) -> None:
    if not js_path or not js_path.exists():
        print("[ERREUR] app.js introuvable.")
        return

    backup_file(js_path)
    content = js_path.read_text(encoding="utf-8", errors="replace")
    bloc_js = construire_js()

    pat_js = re.compile(
        r'(?:// --- [^\n]*initQuizTargetSelector[^\n]*\n)?\(function\s+initQuizTargetSelector\s*\(\)\s*\{[\s\S]*?\}\)\(\);',
        re.MULTILINE,
    )
    if pat_js.search(content):
        content = pat_js.sub(bloc_js.strip(), content, count=1)
        js_path.write_text(content, encoding="utf-8")
        print(f"[OK] initQuizTargetSelector remplacé dans {js_path}")
        return

    js_path.write_text(content + "\n" + bloc_js, encoding="utf-8")
    print(f"[OK] initQuizTargetSelector ajouté dans {js_path}")


if __name__ == "__main__":
    patch_index_html(INDEX_HTML)
    patch_app_js(trouver_app_js(PROJECT_DIR))