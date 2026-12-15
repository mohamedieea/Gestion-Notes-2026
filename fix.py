import os
import re

DOSSIERS_CIBLES = [".", "www"]

def trouver_dossier_site():
    for d in DOSSIERS_CIBLES:
        if os.path.exists(os.path.join(d, "index.html")):
            return d
    for root, _, files in os.walk("."):
        if "index.html" in files:
            return root
    return None

def corriger_liens():
    base_dir = trouver_dossier_site()
    if not base_dir:
        print("Erreur : fichier index.html introuvable.")
        return

    index_path = os.path.join(base_dir, "index.html")
    with open(index_path, "r", encoding="utf-8") as f:
        html = f.read()

    # Détecte si le dossier Module 1 existe sans espace ("Module1") ou avec espace ("Module 1")
    has_module1_nospace = os.path.isdir(os.path.join(base_dir, "Module1"))
    has_module1_space = os.path.isdir(os.path.join(base_dir, "Module 1"))

    if has_module1_nospace and not has_module1_space:
        cible_m1 = "Module1/index.html"
    else:
        cible_m1 = "Module 1/index.html"

    # Corrige les liens vers Module 1 / Module1
    html = re.sub(r'href=["\'](?:\./)?Module\s*1/index\.html["\']', f'href="{cible_m1}"', html)

    # Normalise les liens Module 2
    html = re.sub(r'href=["\'](?:\./)?Module\s*2/([^"\']+)["\']', r'href="Module 2/\1"', html)

    with open(index_path, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"[OK] Liens mis à jour dans : {index_path}")
    print(f"[INFO] Lien Module 1 réglé sur : {cible_m1}")

if __name__ == "__main__":
    corriger_liens()