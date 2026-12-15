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


def restaurer_ou_nettoyer_html(html_path: Path) -> None:
    if not html_path.exists():
        print(f"[ERREUR] index.html introuvable : {html_path}")
        return

    bak = html_path.with_suffix(html_path.suffix + ".bak")
    if bak.exists():
        shutil.copy2(bak, html_path)
        print(f"[OK] index.html restauré depuis la sauvegarde : {bak.name}")

    content = html_path.read_text(encoding="utf-8", errors="replace")
    pat = re.compile(
        r'(?:<!--\s*[^-]*(?:quizModuleSelectorBar|autoEvalQuizPanel)[^-]*-->\s*|<!--\s*Sélecteur Quiz[^>]*-->\s*|<!--\s*Barre liste déroulante[^>]*-->\s*)?<div\s+id="(?:quizModuleSelectorBar|autoEvalQuizPanel)"[\s\S]*?</div>\s*',
        re.IGNORECASE,
    )
    cleaned = pat.sub("", content)
    html_path.write_text(cleaned, encoding="utf-8")
    print(f"[OK] index.html nettoyé : {html_path}")


def restaurer_ou_nettoyer_js(js_path: Path | None) -> None:
    if not js_path or not js_path.exists():
        print("[ERREUR] app.js introuvable.")
        return

    bak = js_path.with_suffix(js_path.suffix + ".bak")
    if bak.exists():
        shutil.copy2(bak, js_path)
        print(f"[OK] app.js restauré depuis la sauvegarde : {bak.name}")

    content = js_path.read_text(encoding="utf-8", errors="replace")
    pat_injected = re.compile(
        r'\n?(?:// --- [^\n]*(?:Quiz|Auto-[ée]valuation|autoeval)[^\n]*\n)?\(function\s+(?:initQuizTargetSelector|initAutoEvalQuizManager|initStrictAutoEvalManager|initLightAutoEvalManager|initSafeAutoEvalManager|initFinalAutoEvalManager|initAutoEvalClean)\s*\(\)\s*\{[\s\S]*?\}\)\(\);?\s*',
        re.MULTILINE | re.IGNORECASE,
    )
    cleaned = pat_injected.sub("\n", content).strip() + "\n"
    js_path.write_text(cleaned, encoding="utf-8")
    print(f"[OK] app.js nettoyé : {js_path}")


if __name__ == "__main__":
    restaurer_ou_nettoyer_html(INDEX_HTML)
    restaurer_ou_nettoyer_js(trouver_app_js(PROJECT_DIR))
    