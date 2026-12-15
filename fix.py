import json
import re
import shutil
from pathlib import Path

# ==============================================================================
# 1. Chemins du projet
# ==============================================================================
PROJECT_DIR = Path(r"C:\Users\mohamed\Documents\GitHub\Gestion-Notes-2026")
INDEX_HTML = PROJECT_DIR / "index.html"
WWW_DIR = PROJECT_DIR / "www"

# Libellés propres affichés dans la liste (aucun fichier data/xml/js)
LABELS_MAP = {
    "module1": "Module 1",
    "systeme_ex": "Système d'exploitation",
    "systeme": "Système d'exploitation",
    "word": "Traitement de texte",
    "excel": "Tableur",
}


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


def scanner_quiz_index_files(www_dir: Path, project_dir: Path) -> list[dict]:
    """
    Parcourt www/ et ne garde QUE les fichiers index.html correspondant aux quiz
    (Module 1, Système d'exploitation, Traitement de texte, Tableur).
    Ignore totalement data/, javascript/, *.xml, *.js.
    """
    resultats = []
    if not www_dir.exists():
        # Valeurs par défaut si le script est exécuté hors du dossier
        return [
            {"label": "Module 1", "indexPath": "www/Module1/index.html", "pageJsPath": "www/Module1/javascript/page.js"},
            {"label": "Système d'exploitation", "indexPath": "www/Module2/systeme_ex/index.html", "pageJsPath": "www/Module2/systeme_ex/javascript/page.js"},
            {"label": "Traitement de texte", "indexPath": "www/Module2/Word/index.html", "pageJsPath": "www/Module2/Word/javascript/page.js"},
            {"label": "Tableur", "indexPath": "www/Module2/Excel/index.html", "pageJsPath": "www/Module2/Excel/javascript/page.js"},
        ]

    for idx_file in sorted(www_dir.rglob("index.html")):
        parts_lower = [p.lower() for p in idx_file.parts]
        # Ignorer les sous-dossiers techniques
        if any(skip in parts_lower for skip in ("data", "javascript", "js", "assets", "css")):
            continue

        parent_name = idx_file.parent.name
        parent_key = parent_name.lower()

        # Ignorer la racine nue de Module2 s'il contient uniquement des sous-dossiers
        if parent_key == "module2":
            continue

        label = LABELS_MAP.get(parent_key, parent_name)
        rel_index = idx_file.relative_to(project_dir).as_posix()

        # Déduit le page.js associé en arrière-plan pour l'éditeur
        js_candidate = idx_file.parent / "javascript" / "page.js"
        if not js_candidate.exists():
            js_candidate = idx_file.parent / "page.js"
        rel_js = js_candidate.relative_to(project_dir).as_posix()

        resultats.append({
            "label": label,
            "indexPath": rel_index,
            "pageJsPath": rel_js,
        })

    return resultats


def backup_file(path: Path) -> None:
    bak = path.with_suffix(path.suffix + ".bak")
    if not bak.exists():
        shutil.copy2(path, bak)


def patch_index_html(html_path: Path, quiz_items: list[dict]) -> None:
    if not html_path.exists():
        print(f"[ERREUR] index.html introuvable : {html_path}")
        return

    backup_file(html_path)
    content = html_path.read_text(encoding="utf-8", errors="replace")

    # Supprimer les anciennes barres de sélection si elles existent
    content = re.sub(
        r'<!--\s*Contrôles Quiz Module 1.*?</div>\s*',
        '',
        content,
        flags=re.DOTALL,
    )
    content = re.sub(
        r'<!--\s*Sélecteur de module/quiz.*?</div>\s*',
        '',
        content,
        flags=re.DOTALL,
    )
    content = re.sub(
        r'<!--\s*Sélecteur Index Quiz \+ Bouton Modifier\s*-->.*?</div>\s*',
        '',
        content,
        flags=re.DOTALL,
    )

    options_html = "\n    ".join(
        f'<option value="{item["indexPath"]}" data-pagejs="{item["pageJsPath"]}">{item["label"]}</option>'
        for item in quiz_items
    )

    controls_html = f"""
<!-- Sélecteur Index Quiz + Bouton Modifier -->
<div id="quizIndexSelectorBar" style="display:inline-flex;flex-wrap:wrap;align-items:center;gap:8px;margin:8px 0;padding:6px 10px;background:#f0f4f8;border:1px solid #cbd5e1;border-radius:6px;">
  <label for="quizIndexSelect" style="font-weight:bold;font-size:13px;">Quiz :</label>
  <select id="quizIndexSelect" style="padding:5px 10px;border-radius:4px;border:1px solid #94a3b8;background:#fff;font-weight:500;">
    {options_html}
  </select>
  <button type="button" id="btnModifierQuizIndex" class="btn btn-modifier-quiz" style="padding:6px 14px;background:#0489B1;color:#fff;border:none;border-radius:4px;cursor:pointer;font-weight:bold;">
    Modifier
  </button>
</div>
"""

    # Insérer juste après le bouton/lien lié à Module 1 (ou Quiz)
    patterns = [
        r'(<(?:button|a)[^>]*>.*?(?:Accéder au Quiz|Module\s*1|module1|Quiz).*?</(?:button|a)>)',
        r'(<div[^>]*id=["\']?module1[^"\']*["\']?[^>]*>.*?</div>)',
    ]
    inserted = False
    for pat in patterns:
        m = re.search(pat, content, re.IGNORECASE | re.DOTALL)
        if m:
            idx = m.end()
            content = content[:idx] + controls_html + content[idx:]
            inserted = True
            break

    if not inserted:
        if "</body>" in content:
            content = content.replace("</body>", controls_html + "\n</body>", 1)
        else:
            content += "\n" + controls_html

    html_path.write_text(content, encoding="utf-8")
    print(f"[OK] index.html mis à jour ({len(quiz_items)} quiz index.html détectés).")


def patch_app_js(js_path: Path | None, quiz_items: list[dict]) -> None:
    if not js_path or not js_path.exists():
        print("[ERREUR] app.js introuvable.")
        return

    backup_file(js_path)
    content = js_path.read_text(encoding="utf-8", errors="replace")

    # Nettoyer d'anciens blocs initModule1QuizManager / initQuizTargetSelector / initQuizIndexSelector
    for marker in ("initModule1QuizManager", "initQuizTargetSelector", "initQuizIndexSelector"):
        content = re.sub(
            rf"// --- [^\n]*\n\(function {marker}\(\)\s*\{{.*?\n\}}\)\(\);\s*",
            "",
            content,
            flags=re.DOTALL,
        )

    quiz_json = json.dumps(quiz_items, ensure_ascii=False, indent=2)

    js_block = f"""
// --- Gestionnaire de sélection des index.html Quiz + Bouton Modifier ---
(function initQuizIndexSelector() {{
  const QUIZ_INDEX_LIST = {quiz_json};

  function syncQuizSelect() {{
    const sel = document.getElementById("quizIndexSelect");
    if (!sel) return;

    if (sel.options.length === 0) {{
      QUIZ_INDEX_LIST.forEach((item) => {{
        const opt = document.createElement("option");
        opt.value = item.indexPath;
        opt.dataset.pagejs = item.pageJsPath;
        opt.textContent = item.label;
        sel.appendChild(opt);
      }});
    }}

    const updateActive = () => {{
      const chosenOpt = sel.options[sel.selectedIndex];
      if (!chosenOpt) return;
      window.activeQuizIndex = chosenOpt.value;
      window.activeQuizFile = chosenOpt.dataset.pagejs || chosenOpt.value;

      if (window.appController && typeof window.appController.setActiveQuizFile === "function") {{
        window.appController.setActiveQuizFile(window.activeQuizFile, window.activeQuizIndex);
      }}
    }};

    sel.addEventListener("change", updateActive);
    updateActive();
  }}

  function bindModifierButton() {{
    const btn = document.getElementById("btnModifierQuizIndex");
    const sel = document.getElementById("quizIndexSelect");
    if (!btn) return;

    btn.addEventListener("click", (e) => {{
      e.preventDefault();
      const chosenOpt = sel ? sel.options[sel.selectedIndex] : null;
      const label = chosenOpt ? chosenOpt.textContent : "Module 1";
      const indexPath = chosenOpt ? chosenOpt.value : "www/Module1/index.html";
      const pageJsPath = (chosenOpt && chosenOpt.dataset.pagejs) || "www/Module1/javascript/page.js";

      window.activeQuizIndex = indexPath;
      window.activeQuizFile = pageJsPath;

      if (typeof window.openFullQuizEditor === "function") {{
        window.openFullQuizEditor(label, pageJsPath, indexPath);
      }} else if (window.appController && typeof window.appController.openQuizEditor === "function") {{
        window.appController.openQuizEditor(label, pageJsPath, indexPath);
      }} else {{
        alert("Modification du quiz : " + label + "\\nFichier index : " + indexPath);
      }}
    }});
  }}

  document.addEventListener("DOMContentLoaded", () => {{
    syncQuizSelect();
    bindModifierButton();
  }});
}})();
"""

    js_path.write_text(content + "\n" + js_block, encoding="utf-8")
    print(f"[OK] app.js mis à jour : {js_path}")


if __name__ == "__main__":
    items = scanner_quiz_index_files(WWW_DIR, PROJECT_DIR)
    for it in items:
        print(f"  -> {it['label']} : {it['indexPath']}")
    patch_index_html(INDEX_HTML, items)
    patch_app_js(trouver_app_js(PROJECT_DIR), items)