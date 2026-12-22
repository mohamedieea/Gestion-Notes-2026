import shutil
from pathlib import Path

# Passez à False pour supprimer réellement après vérification de la liste
DRY_RUN = True

# Supprimer aussi les anciens scripts .py de patch générés pendant l'édition
REMOVE_PATCH_SCRIPTS = False

PROJECT_DIR = Path(__file__).resolve().parent

FILE_PATTERNS = [
    "*.bak",
    "*.tmp",
    "*.temp",
    "*.old",
    "*.orig",
    "*.log",
    "*~",
    "Thumbs.db",
    "desktop.ini",
    ".DS_Store",
]

CACHE_DIRS = {
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    ".ipynb_checkpoints",
}

PATCH_SCRIPTS = {
    "apply_modif_index.py",
    "patch_controle_tp.py",
    "patch_alerte_comportement.py",
    "fix_alerte_freeze.py",
    "patch_alerte_convocation.py",
    "AJOU.py",
    "AJOU_PRINT.py",
}

PROTECTED_NAMES = {
    ".git",
    "index.html",
    "clean_project.py",
}


def collect_targets(root: Path):
    files_to_remove = []
    dirs_to_remove = []

    for path in root.rglob("*"):
        if any(part == ".git" for part in path.parts):
            continue
        if path.name in PROTECTED_NAMES and path.parent == root:
            continue

        if path.is_dir():
            if path.name in CACHE_DIRS:
                dirs_to_remove.append(path)
        elif path.is_file():
            matched_pattern = any(path.match(pat) for pat in FILE_PATTERNS)
            matched_patch = REMOVE_PATCH_SCRIPTS and (path.name in PATCH_SCRIPTS) and (path.parent == root)
            if matched_pattern or matched_patch:
                files_to_remove.append(path)

    # Trier les dossiers du plus profond au plus haut pour éviter les conflits
    dirs_to_remove.sort(key=lambda p: len(p.parts), reverse=True)
    return files_to_remove, dirs_to_remove


def clean_project():
    files, dirs = collect_targets(PROJECT_DIR)

    print(f"Dossier cible : {PROJECT_DIR}")
    print(f"Mode : {'SIMULATION (aucune suppression)' if DRY_RUN else 'SUPPRESSION REELLE'}")
    print("-" * 60)

    for f in files:
        rel = f.relative_to(PROJECT_DIR)
        if DRY_RUN:
            print(f"[DRY-RUN] Fichier : {rel}")
        else:
            f.unlink(missing_ok=True)
            print(f"[SUPPRIME] Fichier : {rel}")

    for d in dirs:
        rel = d.relative_to(PROJECT_DIR)
        if DRY_RUN:
            print(f"[DRY-RUN] Dossier : {rel}")
        else:
            shutil.rmtree(d, ignore_errors=True)
            print(f"[SUPPRIME] Dossier : {rel}")

    print("-" * 60)
    print(f"Total : {len(files)} fichier(s), {len(dirs)} dossier(s).")
    if DRY_RUN:
        print("Pour appliquer : mettez DRY_RUN = False dans clean_project.py puis relancez.")


if __name__ == "__main__":
    clean_project()