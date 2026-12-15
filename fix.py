import os
import re
from pathlib import Path

EXT_CIBLES = {".html", ".js"}
DOSSIERS_IGNORES = {".git", "node_modules", "__pycache__"}


def trouver_racine(depart="."):
    base = Path(depart).resolve()
    if (base / "index.html").exists():
        return base
    for sous_dossier in ("www", "Gestion-Notes-2026"):
        if (base / sous_dossier / "index.html").exists():
            return (base / sous_dossier).resolve()
    for p in base.rglob("index.html"):
        if not any(part in DOSSIERS_IGNORES for part in p.parts):
            return p.parent.resolve()
    return base


def renommer_dossiers_sans_espace(racine: Path):
    for ancien_nom, nouveau_nom in [("Module 1", "Module1"), ("Module 2", "Module2")]:
        ancien = racine / ancien_nom
        nouveau = racine / nouveau_nom
        if ancien.is_dir() and not nouveau.exists():
            ancien.rename(nouveau)
            print(f"[DOSSIER] '{ancien_nom}' renommé en '{nouveau_nom}'")


def corriger_liens(racine: Path):
    fichiers_modifies = 0
    liens_corriges = 0

    for fichier in racine.rglob("*"):
        if not fichier.is_file():
            continue
        if any(part in DOSSIERS_IGNORES for part in fichier.parts):
            continue
        if fichier.suffix.lower() not in EXT_CIBLES:
            continue

        try:
            contenu = fichier.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            contenu = fichier.read_text(encoding="latin-1")

        nouveau_contenu = re.sub(
            r"Module(?:%20|\s+)?1", "Module1", contenu, flags=re.IGNORECASE
        )
        nouveau_contenu = re.sub(
            r"Module(?:%20|\s+)?2", "Module2", nouveau_contenu, flags=re.IGNORECASE
        )

        if nouveau_contenu != contenu:
            nb_m1 = len(re.findall(r"Module(?:%20|\s+)?1", contenu, flags=re.IGNORECASE))
            nb_m2 = len(re.findall(r"Module(?:%20|\s+)?2", contenu, flags=re.IGNORECASE))
            fichier.write_text(nouveau_contenu, encoding="utf-8")
            fichiers_modifies += 1
            liens_corriges += nb_m1 + nb_m2
            print(f"[OK] {fichier.relative_to(racine)} mis à jour")

    print(f"\nTerminé : {liens_corriges} lien(s) corrigé(s) dans {fichiers_modifies} fichier(s).")


if __name__ == "__main__":
    racine_projet = trouver_racine(".")
    print(f"Dossier racine : {racine_projet}")
    renommer_dossiers_sans_espace(racine_projet)
    corriger_liens(racine_projet)