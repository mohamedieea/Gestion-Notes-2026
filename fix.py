import re
from pathlib import Path

ROOT_DIR = Path(r"C:\Users\mohamed\Documents\GitHub\Gestion-Notes-2026")
EXTENSIONS = {".html", ".js"}
IGNORED_DIRS = {".git", "node_modules", "__pycache__"}


def ajouter_www_aux_liens(root: Path):
    if not root.exists():
        print(f"[ERREUR] Dossier introuvable : {root}")
        return

    fichiers_modifies = 0
    total_modifs = 0

    for fichier in root.rglob("*"):
        if not fichier.is_file():
            continue
        if any(part in IGNORED_DIRS for part in fichier.parts):
            continue
        if fichier.suffix.lower() not in EXTENSIONS:
            continue

        try:
            contenu = fichier.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            contenu = fichier.read_text(encoding="latin-1")

        # إذا كان الملف أصلاً داخل www، فالمسار من داخله يكون مباشر أو ../www حسب الحاجة
        dans_www = "www" in fichier.parts
        prefixe_cible = "" if dans_www else "www/"

        nouveau = contenu

        # 1. توحيد Module 1 / Module%201 / Module1 وتجنب تكرار www/
        nouveau, n1 = re.subn(
            r"(?<!www/)(?:\./)?Module(?:%20|\s*)1/",
            f"{prefixe_cible}Module1/",
            nouveau,
            flags=re.IGNORECASE,
        )

        # 2. توحيد Module 2 / Module%202 / Module2 وتجنب تكرار www/
        nouveau, n2 = re.subn(
            r"(?<!www/)(?:\./)?Module(?:%20|\s*)2/",
            f"{prefixe_cible}Module2/",
            nouveau,
            flags=re.IGNORECASE,
        )

        # 3. إزالة أي تكرار لـ www/www/ إن وُجد
        nouveau, n3 = re.subn(r"(?:www/){2,}", "www/", nouveau, flags=re.IGNORECASE)

        nb = n1 + n2 + n3
        if nb > 0 and nouveau != contenu:
            fichier.write_text(nouveau, encoding="utf-8")
            fichiers_modifies += 1
            total_modifs += nb
            print(f"[OK] {fichier.relative_to(root)} ({nb} تعديل)")

    print(f"\nالنتيجة: {total_modifs} تعديل في {fichiers_modifies} ملف.")


if __name__ == "__main__":
    ajouter_www_aux_liens(ROOT_DIR)