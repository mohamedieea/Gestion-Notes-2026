import re
import shutil
from pathlib import Path

# ==============================================================================
# 1. Chemins du projet
# ==============================================================================
PROJECT_DIR = Path(r"C:\Users\mohamed\Documents\GitHub\Gestion-Notes-2026")
INDEX_HTML = PROJECT_DIR / "index.html"
APP_JS = PROJECT_DIR / "js" / "app.js"
WWW_DIR = PROJECT_DIR / "www"

# ==============================================================================
# 2. Bloc HTML : sélecteur de module/quiz + bouton Modifier (Module 1)
# ==============================================================================
CONTROLS_HTML = """
<!-- Sélecteur de module/quiz + bouton Modifier (Module 1) -->
<div id="quizModuleSelectorBar" class="quiz-module-bar" style="display:inline-flex;flex-wrap:wrap;align-items:center;gap:8px;margin:8px 0;padding:6px 10px;background:#f0f4f8;border:1px solid #cbd5e1;border-radius:6px;">
  <label for="quizTargetSelect" style="font-weight:bold;font-size:13px;">Cible Quiz :</label>
  <select id="quizTargetSelect" style="padding:5px 8px;border-radius:4px;border:1px solid #94a3b8;background:#fff;">
    <option value="www/Module1/page.js">Module 1</option>
    <option value="www/Module2/page.js">Module 2</option>
    <option value="www/Module2/systeme_ex/page.js">Système d'exploitation (Module 2)</option>
    <option value="www/Module2/Word/page.js">Traitement de texte / Word (Module 2)</option>
    <option value="www/Module2/Excel/page.js">Tableur / Excel (Module 2)</option>
  </select>
  <button type="button" id="btnModifierModule1" class="btn btn-modifier-m1" style="padding:5px 12px;background:#0489B1;color:#fff;border:none;border-radius:4px;cursor:pointer;font-weight:bold;">
    Modifier
  </button>
</div>
"""

# ==============================================================================
# 3. Bloc JS : synchronisation de la liste + ouverture de l'éditeur
# ==============================================================================
CONTROLS_JS = """
// --- Synchronisation sélecteur Module 1 / Module 2 / Système / Word / Excel ---
(function initQuizTargetSelector() {
  const DEFAULT_TARGETS = [
    { label: "Module 1", path: "www/Module1/page.js" },
    { label: "Module 2", path: "www/Module2/page.js" },
    { label: "Système d'exploitation (Module 2)", path: "www/Module2/systeme_ex/page.js" },
    { label: "Traitement de texte / Word (Module 2)", path: "www/Module2/Word/page.js" },
    { label: "Tableur / Excel (Module 2)", path: "www/Module2/Excel/page.js" }
  ];

  function populateSelect() {
    const sel = document.getElementById("quizTargetSelect");
    if (!sel) return;

    const existingValues = new Set(Array.from(sel.options).map((o) => o.value));
    DEFAULT_TARGETS.forEach((item) => {
      if (!existingValues.has(item.path)) {
        const opt = document.createElement("option");
        opt.value = item.path;
        opt.textContent = item.label;
        sel.appendChild(opt);
        existingValues.add(item.path);
      }
    });

    if (!sel.value && sel.options.length > 0) {
      sel.selectedIndex = 0;
      window.activeQuizFile = sel.value;
    }
  }

  function bindSelectorEvents() {
    const sel = document.getElementById("quizTargetSelect");
    const btnMod = document.getElementById("btnModifierModule1");

    if (sel) {
      sel.addEventListener("change", () => {
        window.activeQuizFile = sel.value;
        if (window.appController && typeof window.appController.setActiveQuizFile === "function") {
          window.appController.setActiveQuizFile(sel.value);
        }
      });
    }

    if (btnMod) {
      btnMod.addEventListener("click", (e) => {
        e.preventDefault();
        const chosenPath = (sel && sel.value) || window.activeQuizFile || "www/Module1/page.js";
        const chosenLabel = (sel && sel.options[sel.selectedIndex]) ? sel.options[sel.selectedIndex].text : "Module 1";
        window.activeQuizFile = chosenPath;

        if (typeof window.openFullQuizEditor === "function") {
          window.openFullQuizEditor(chosenLabel, chosenPath);
        } else if (window.appController && typeof window.appController.openQuizEditor === "function") {
          window.appController.openQuizEditor(chosenLabel, chosenPath);
        } else {
          alert("Cible sélectionnée : " + chosenLabel + " (" + chosenPath + ")");
        }
      });
    }
  }

  document.addEventListener("DOMContentLoaded", () => {
    populateSelect();
    bindSelectorEvents();
  });
})();
"""


def backup_file(path: Path) -> None:
    bak = path.with_suffix(path.suffix + ".bak")
    if not bak.exists():
        shutil.copy2(path, bak)


def patch_index_html(html_path: Path) -> None:
    if not html_path.exists():
        print(f"[ERREUR] index.html introuvable : {html_path}")
        return

    backup_file(html_path)
    content = html_path.read_text(encoding="utf-8", errors="replace")

    if "quizModuleSelectorBar" in content:
        print("[INFO] La barre de sélection et le bouton Modifier sont déjà présents dans index.html.")
        return

    # Cherche un bouton ou lien lié à Module 1 / module1 / quiz pour placer la barre juste après
    patterns = [
        r'(<(?:button|a)[^>]*>.*?(?:Module\s*1|module1|Quiz\s*Module\s*1).*?</(?:button|a)>)',
        r'(<div[^>]*id=["\']?module1[^"\']*["\']?[^>]*>.*?</div>)',
    ]
    inserted = False
    for pat in patterns:
        m = re.search(pat, content, re.IGNORECASE | re.DOTALL)
        if m:
            idx = m.end()
            content = content[:idx] + CONTROLS_HTML + content[idx:]
            inserted = True
            break

    if not inserted:
        if "</body>" in content:
            content = content.replace("</body>", CONTROLS_HTML + "\n</body>", 1)
        else:
            content += "\n" + CONTROLS_HTML

    html_path.write_text(content, encoding="utf-8")
    print(f"[OK] index.html mis à jour : {html_path}")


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


def patch_app_js(js_path: Path | None) -> None:
    if not js_path or not js_path.exists():
        print("[ERREUR] app.js introuvable.")
        return

    backup_file(js_path)
    content = js_path.read_text(encoding="utf-8", errors="replace")

    if "initQuizTargetSelector" in content:
        print("[INFO] initQuizTargetSelector est déjà présent dans app.js.")
        return

    # Ajoute aussi dynamiquement les fichiers .js/.xml trouvés dans www si présents
    extra_entries = []
    if WWW_DIR.exists():
        for p in sorted(WWW_DIR.rglob("*")):
            if p.is_file() and p.suffix.lower() in {".js", ".xml"} and not p.name.endswith(".bak"):
                if "page" in p.name.lower() or "quiz" in str(p).lower():
                    rel = p.relative_to(PROJECT_DIR).as_posix()
                    label = f"{p.parent.name}/{p.name}"
                    extra_entries.append((label, rel))

    js_block = CONTROLS_JS
    if extra_entries:
        extra_js = ",\n    ".join(
            f'{{ label: "{lbl.replace(chr(34), "")}", path: "{pth}" }}'
            for lbl, pth in extra_entries[:25]
        )
        js_block = js_block.replace(
            "const DEFAULT_TARGETS = [",
            f"const DEFAULT_TARGETS = [\n    {extra_js},",
            1,
        )

    js_path.write_text(content + "\n" + js_block, encoding="utf-8")
    print(f"[OK] app.js mis à jour : {js_path}")


if __name__ == "__main__":
    patch_index_html(INDEX_HTML)
    patch_app_js(trouver_app_js(PROJECT_DIR))