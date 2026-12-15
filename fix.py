import re
import shutil
from pathlib import Path

PROJECT_DIR = Path(r"C:\Users\mohamed\Documents\GitHub\Gestion-Notes-2026")


def trouver_app_js_cible(base_dir: Path) -> Path | None:
    candidats = [
        base_dir / "js" / "app.js",
        base_dir / "app.js",
        base_dir / "www" / "js" / "app.js",
    ]
    for c in candidats:
        if c.exists() and "refreshAllViews" in c.read_text(encoding="utf-8", errors="replace"):
            return c
    for p in base_dir.rglob("app.js"):
        if ".bak" not in p.name and "refreshAllViews" in p.read_text(encoding="utf-8", errors="replace"):
            return p
    return None


def corriger_fichier(js_path: Path) -> None:
    bak = js_path.with_suffix(".js.bak")
    if not bak.exists():
        shutil.copy2(js_path, bak)

    code = js_path.read_text(encoding="utf-8", errors="replace")

    # 1. Sécuriser l'appel direct this.renderQuizAdminForm(...) dans refreshAllViews
    code = re.sub(
        r"\bthis\.renderQuizAdminForm\s*\(([^)]*)\)",
        r"(typeof this.renderQuizAdminForm === 'function' && this.renderQuizAdminForm(\1))",
        code,
    )

    # 2. Ajouter renderQuizAdminForm directement dans la classe AppController si absent
    if "renderQuizAdminForm(" not in code and "renderQuizAdminForm =" not in code:
        methode_code = """
  renderQuizAdminForm() {
    const container = document.getElementById("quizAdminFormContainer");
    if (!container) return;
    if (!container.dataset.initialized) {
      container.dataset.initialized = "1";
    }
  }
"""
        match_refresh = re.search(r"(\n\s*refreshAllViews\s*\([^)]*\)\s*\{)", code)
        if match_refresh:
            pos = match_refresh.start()
            code = code[:pos] + "\n" + methode_code + code[pos:]

    # 3. Garde globale de secours sur AppController.prototype et window.appController
    garde_globale = """
// Garde automatique anti-régression pour renderQuizAdminForm
(function ensureRenderQuizAdminForm() {
  if (typeof AppController !== "undefined" && AppController.prototype) {
    if (typeof AppController.prototype.renderQuizAdminForm !== "function") {
      AppController.prototype.renderQuizAdminForm = function () {
        const c = document.getElementById("quizAdminFormContainer");
        if (c && !c.dataset.initialized) c.dataset.initialized = "1";
      };
    }
  }
  if (window.appController && typeof window.appController.renderQuizAdminForm !== "function") {
    window.appController.renderQuizAdminForm = function () {};
  }
})();
"""
    if "ensureRenderQuizAdminForm" not in code:
        code = code + "\n" + garde_globale

    js_path.write_text(code, encoding="utf-8")
    print(f"[OK] Fichier corrigé : {js_path} (sauvegarde : {bak.name})")


if __name__ == "__main__":
    cible = trouver_app_js_cible(PROJECT_DIR)
    if cible:
        corriger_fichier(cible)
    else:
        print("[ERREUR] Aucun app.js contenant refreshAllViews trouvé dans", PROJECT_DIR)