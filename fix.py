import os
import json
import re

# 1. Base de données des 25 questions par chapitre (Module 2)
QUIZ_DATA = {
    "systeme_ex": [
        {
            "id": 1,
            "question": "Quel est le rôle principal d'un système d'exploitation (SE) ?",
            "options": [
                "Gérer toutes les ressources matérielles et logicielles de l'ordinateur",
                "Uniquement rédiger des lettres et des rapports",
                "Dessiner des schémas électroniques",
                "Protéger l'écran contre la poussière"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 2,
            "question": "Que signifie la caractéristique « Multitâche » d'un système d'exploitation ?",
            "options": [
                "Permet d'exécuter plusieurs programmes en même temps",
                "Permet d'utiliser plusieurs claviers simultanément",
                "Fonctionne sans carte mère",
                "Supprime les fichiers automatiquement"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 3,
            "question": "Lequel de ces systèmes est multitâche et multi-utilisateur ?",
            "options": [
                "MS-DOS",
                "Windows 10 / Linux / Unix",
                "BIOS",
                "Paint"
            ],
            "reponse": 1,
            "points": 1
        },
        {
            "id": 4,
            "question": "Où se situe généralement le bouton « Démarrer » sur la barre des tâches Windows ?",
            "options": [
                "En haut à droite de l'écran",
                "En bas à gauche de l'écran",
                "Au milieu du bureau",
                "Dans la corbeille"
            ],
            "reponse": 1,
            "points": 1
        },
        {
            "id": 5,
            "question": "Quel raccourci clavier permet d'ouvrir l'Explorateur Windows ?",
            "options": [
                "Touche Windows + E",
                "Ctrl + P",
                "Alt + F4",
                "Ctrl + Z"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 6,
            "question": "Dans la fenêtre de l'Explorateur Windows, qu'affiche le volet de gauche ?",
            "options": [
                "L'arborescence des dossiers et disques",
                "La liste des imprimantes réseau uniquement",
                "L'historique de navigation web",
                "Les polices d'écriture"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 7,
            "question": "Quelle est la différence entre un « Fichier » et un « Dossier » ?",
            "options": [
                "Un fichier contient des informations ou instructions ; un dossier regroupe des fichiers et sous-dossiers",
                "Un dossier ne peut pas être renommé",
                "Un fichier ne peut pas être déplacé",
                "Il n'y a aucune différence"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 8,
            "question": "Quelle est la longueur maximale du nom d'un fichier sous Windows selon le cours ?",
            "options": [
                "64 caractères",
                "128 caractères",
                "255 caractères",
                "1024 caractères"
            ],
            "reponse": 2,
            "points": 1
        },
        {
            "id": 9,
            "question": "Quelle est l'unité de mesure de base de la taille d'un fichier ?",
            "options": [
                "Le Hertz (Hz)",
                "L'Octet",
                "Le Pixel",
                "Le Point"
            ],
            "reponse": 1,
            "points": 1
        },
        {
            "id": 10,
            "question": "Quelle extension caractérise un fichier programme (application exécutable) sous Windows ?",
            "options": [
                ".txt",
                ".exe ou .com",
                ".jpg",
                ".pdf"
            ],
            "reponse": 1,
            "points": 1
        },
        {
            "id": 11,
            "question": "Dans le chemin C:\\Doc_Info\\MesPhotos\\dessin1.jpg, que représente « C:\\ » ?",
            "options": [
                "La racine (le disque local)",
                "Un fichier image",
                "Un sous-dossier",
                "Un raccourci bureau"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 12,
            "question": "Quelle extension correspond à un fichier image ?",
            "options": [
                ".jpg / .png / .bmp",
                ".xls / .xlsx",
                ".doc / .docx",
                ".wav"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 13,
            "question": "Pour sélectionner plusieurs éléments consécutifs, quelle touche faut-il maintenir enfoncée ?",
            "options": [
                "Shift (Maj)",
                "Alt",
                "Tab",
                "Echap"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 14,
            "question": "Pour sélectionner plusieurs éléments non consécutifs, quelle touche faut-il maintenir enfoncée ?",
            "options": [
                "Ctrl",
                "Shift",
                "Verr Maj",
                "Espace"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 15,
            "question": "Après avoir saisi le nom d'un nouveau dossier, par quelle touche valide-t-on ?",
            "options": [
                "Entrée",
                "Echap",
                "Suppr",
                "F1"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 16,
            "question": "Que devient un fichier supprimé normalement tant que la corbeille n'est pas vidée ?",
            "options": [
                "Il est définitivement perdu",
                "Il reste dans la corbeille et peut être récupéré via la commande « Restaurer »",
                "Il est compressé en .rar",
                "Il est envoyé par e-mail"
            ],
            "reponse": 1,
            "points": 1
        },
        {
            "id": 17,
            "question": "Quel est l'effet de la commande « Vider la corbeille » ?",
            "options": [
                "Renommer la corbeille",
                "Supprimer définitivement les éléments et libérer de l'espace disque",
                "Restaurer tous les fichiers",
                "Masquer les icônes du bureau"
            ],
            "reponse": 1,
            "points": 1
        },
        {
            "id": 18,
            "question": "Quelle est la différence entre « Copier » et « Couper (Déplacer) » ?",
            "options": [
                "Copier duplique l'élément en gardant l'original ; Couper le déplace vers un nouvel emplacement",
                "Couper duplique l'élément et Copier le supprime",
                "Aucune différence",
                "Copier ne fonctionne que sur les images"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 19,
            "question": "Quel est le raccourci clavier pour « Copier » ?",
            "options": [
                "Ctrl + C",
                "Ctrl + V",
                "Ctrl + X",
                "Ctrl + Z"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 20,
            "question": "Quel est le raccourci clavier pour « Annuler » la dernière opération ?",
            "options": [
                "Ctrl + Z",
                "Ctrl + C",
                "Ctrl + X",
                "Ctrl + A"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 21,
            "question": "Quel est le raccourci clavier pour « Couper » un élément ?",
            "options": [
                "Ctrl + X",
                "Ctrl + V",
                "Ctrl + C",
                "Ctrl + S"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 22,
            "question": "Quel logiciel est utilisé dans le TP pour compresser un dossier ?",
            "options": [
                "WinRAR",
                "Paint",
                "WordPad",
                "Bloc-notes"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 23,
            "question": "Où consulte-t-on l'édition de Windows, le processeur et la mémoire RAM ?",
            "options": [
                "Dans les Propriétés du système / Poste de travail",
                "Dans la barre de défilement",
                "Dans le menu Police de Word",
                "Dans la corbeille"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 24,
            "question": "Comment affiche-t-on le menu contextuel d'un dossier ou du bureau ?",
            "options": [
                "En faisant un clic-droit avec la souris",
                "En appuyant deux fois sur Shift",
                "En fermant la fenêtre",
                "En utilisant la molette uniquement"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 25,
            "question": "À quoi sert un raccourci (Raccourci bureau) vers un dossier ?",
            "options": [
                "Accéder rapidement au dossier sans dupliquer son contenu",
                "Augmenter la capacité du disque dur",
                "Changer la langue du clavier",
                "Supprimer le dossier d'origine"
            ],
            "reponse": 0,
            "points": 1
        }
    ],
    "Word": [
        {
            "id": 1,
            "question": "Qu'est-ce qu'un logiciel de traitement de texte (Texteur) ?",
            "options": [
                "Un logiciel d'application permettant d'élaborer, mettre en forme et imprimer un document texte",
                "Un système d'exploitation",
                "Un logiciel de calcul financier uniquement",
                "Un navigateur Internet"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 2,
            "question": "Lequel de ces logiciels est un traitement de texte ?",
            "options": [
                "Microsoft Word / OpenOffice Writer",
                "Microsoft Excel",
                "Explorateur Windows",
                "WinRAR"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 3,
            "question": "Quels sont les trois éléments principaux de la fenêtre Microsoft Word ?",
            "options": [
                "Le ruban, la zone de rédaction et la barre d'état",
                "La barre de formule et les cellules A1:Z10",
                "L'arborescence des disques C et D",
                "La corbeille et le panneau de configuration"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 4,
            "question": "Quelles informations affiche la barre d'état en bas de la fenêtre Word ?",
            "options": [
                "Numéro de page, nombre de mots, langue, modes d'affichage et zoom",
                "Les dossiers du disque dur",
                "Les formules mathématiques",
                "La vitesse du processeur"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 5,
            "question": "Quelle touche permet de créer un nouveau paragraphe lors de la saisie ?",
            "options": [
                "Entrée",
                "Espace",
                "Tabulation",
                "Echap"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 6,
            "question": "Quelle règle de saisie doit-on respecter entre deux mots ?",
            "options": [
                "Séparer les mots par un seul espace",
                "Laisser une ligne vide entre chaque mot",
                "Appuyer sur Entrée après chaque mot",
                "Ne mettre aucun espace"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 7,
            "question": "Comment sélectionne-t-on rapidement un mot dans Word ?",
            "options": [
                "En faisant un double-clic sur le mot",
                "En appuyant sur Alt + F4",
                "En cliquant sur Fichier",
                "En changeant la police"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 8,
            "question": "Comment sélectionne-t-on une ligne entière depuis la marge gauche ?",
            "options": [
                "Placer le pointeur dans la marge gauche de la ligne et cliquer une fois",
                "Cliquer trois fois au milieu d'un mot",
                "Appuyer sur Suppr",
                "Réduire la fenêtre"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 9,
            "question": "Dans quel groupe de l'onglet Accueil trouve-t-on Couper, Copier et Coller ?",
            "options": [
                "Presse-papiers",
                "Illustrations",
                "Arrière-plan de page",
                "Pages"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 10,
            "question": "Que signalent les soulignements ondulés rouges et verts dans Word ?",
            "options": [
                "Rouge : faute d'orthographe ; Vert : erreur de grammaire",
                "Rouge : texte copié ; Vert : texte imprimé",
                "Rouge : lien web ; Vert : tableau",
                "Ils n'ont aucune signification"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 11,
            "question": "Quels sont les 4 niveaux hiérarchiques d'un document Word ?",
            "options": [
                "Caractère, Paragraphe, Page et Section",
                "Ligne, Colonne, Cellule et Feuille",
                "Dossier, Fichier, Racine et Icône",
                "Titre, Image, Forme et Graphique"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 12,
            "question": "Où modifie-t-on la police, la taille, le gras, l'italique et la couleur du texte ?",
            "options": [
                "Dans le groupe Police de l'onglet Accueil (ou la mini barre d'outils)",
                "Dans le groupe Tableaux de l'onglet Insertion",
                "Dans l'Explorateur Windows",
                "Dans la barre d'état"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 13,
            "question": "Quelle est la différence entre « Interligne » et « Espacement avant/après » ?",
            "options": [
                "L'interligne est l'espace entre les lignes d'un paragraphe ; l'espacement est la distance avant ou après le paragraphe",
                "Les deux changent la couleur de la page",
                "L'interligne ne s'applique qu'aux tableaux",
                "L'espacement modifie la taille des images"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 14,
            "question": "Quels sont les 4 types d'alignement d'un paragraphe ?",
            "options": [
                "À gauche, Centré, À droite et Justifié",
                "Haut, Bas, Diagonal et Circulaire",
                "Portrait et Paysage",
                "Gras et Italique"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 15,
            "question": "Quel est le rôle du bouton « Reproduire la mise en forme » (pinceau) ?",
            "options": [
                "Copier la mise en forme d'un texte pour l'appliquer à un autre texte",
                "Supprimer tout le document",
                "Insérer un tableau",
                "Renommer le fichier"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 16,
            "question": "Comment appelle-t-on l'intersection d'une ligne et d'une colonne dans un tableau ?",
            "options": [
                "Une cellule",
                "Une marge",
                "Un en-tête",
                "Une section"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 17,
            "question": "Dans quel onglet insère-t-on un tableau, une image, des formes, un WordArt ou un SmartArt ?",
            "options": [
                "Onglet Insertion",
                "Onglet Révision",
                "Onglet Affichage",
                "Onglet Publipostage"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 18,
            "question": "Quels formats d'images sont supportés par Microsoft Word ?",
            "options": [
                "JPG (JPEG), PNG, BMP et WMF",
                "MP3 et WAV",
                "XLSX et CSV",
                "EXE et COM"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 19,
            "question": "Quels groupes composent l'onglet « Format » sous « Outils Image » ?",
            "options": [
                "Ajuster, Style d'image, Organiser et Taille",
                "Formules, Fonctions et Graphiques",
                "Puces et Numérotation",
                "Marges et Orientation"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 20,
            "question": "Quelles sont les deux orientations possibles d'une page dans Word ?",
            "options": [
                "Portrait et Paysage",
                "Gauche et Droite",
                "Gras et Souligné",
                "Recto et Verso"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 21,
            "question": "Que sont l'en-tête et le pied de page ?",
            "options": [
                "Des bandes horizontales affichées en haut et en bas des pages du document",
                "Des formules de calcul",
                "Des icônes du bureau Windows",
                "Des bordures de cellules Excel"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 22,
            "question": "Dans quel cas utilise-t-on les « Sections » dans un document Word ?",
            "options": [
                "Pour appliquer une mise en page différente (colonnes, numérotation partielle, en-têtes différents) à une partie du document",
                "Uniquement pour changer la couleur du texte",
                "Uniquement pour enregistrer le fichier",
                "Pour fermer Word"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 23,
            "question": "Où trouve-t-on la commande « Bordures de page » ?",
            "options": [
                "Onglet Mise en page, groupe Arrière-plan de page",
                "Onglet Accueil, groupe Presse-papiers",
                "Dans la barre d'état",
                "Dans la corbeille"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 24,
            "question": "Dans l'activité pratique N°8, quelles sont les marges demandées ?",
            "options": [
                "Gauche : 2,5 cm ; Droite : 2,5 cm ; Haut : 2 cm ; Bas : 2 cm",
                "Gauche : 1 cm ; Droite : 1 cm ; Haut : 1 cm ; Bas : 1 cm",
                "Gauche : 5 cm ; Droite : 5 cm ; Haut : 4 cm ; Bas : 4 cm",
                "0 cm partout"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 25,
            "question": "Comment accède-t-on aux paramètres d'impression d'un document Word ?",
            "options": [
                "Menu Fichier > Imprimer",
                "Onglet Insertion > Tableau",
                "Double-clic sur la règle",
                "Touche Echap"
            ],
            "reponse": 0,
            "points": 1
        }
    ],
    "Excel": [
        {
            "id": 1,
            "question": "Qu'est-ce qu'un tableur (ou chiffrier) ?",
            "options": [
                "Un logiciel d'application permettant de créer des feuilles de calcul, effectuer des calculs et générer des graphiques",
                "Un logiciel de retouche photo",
                "Un système d'exploitation",
                "Un lecteur audio"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 2,
            "question": "Lequel de ces logiciels est un tableur ?",
            "options": [
                "Microsoft Excel / LibreOffice Calc / Lotus 123",
                "Microsoft Word / WordPad",
                "Paint",
                "WinRAR"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 3,
            "question": "Quelle est la différence entre un « Classeur » et une « Feuille de calcul » ?",
            "options": [
                "Un classeur est un document Excel contenant plusieurs feuilles de calcul",
                "Une feuille de calcul contient plusieurs classeurs",
                "Un classeur est une seule cellule",
                "Aucune différence"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 4,
            "question": "Combien de lignes et de colonnes comporte une feuille de calcul Excel ?",
            "options": [
                "1 048 576 lignes et 16 384 colonnes",
                "100 lignes et 26 colonnes",
                "65 536 lignes et 100 colonnes",
                "10 000 lignes et 500 colonnes"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 5,
            "question": "Quelle est l'adresse de la cellule située à l'intersection de la colonne A et de la ligne 2 ?",
            "options": [
                "A2",
                "2A",
                "AA2",
                "B2"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 6,
            "question": "Laquelle de ces saisies est une formule Excel valide ?",
            "options": [
                "=D3+D4",
                "Lycée Ibn Batouta",
                "01/06/2011",
                "125,45"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 7,
            "question": "Par quel symbole commence obligatoirement toute formule ou fonction dans Excel ?",
            "options": [
                "Le signe égal (=)",
                "L'astérisque (*)",
                "Les deux-points (:)",
                "Le point-virgule (;)"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 8,
            "question": "Comment note-t-on la plage de cellules adjacentes allant de B1 à D5 ?",
            "options": [
                "B1:D5",
                "B1;D5",
                "B1-D5",
                "B1+D5"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 9,
            "question": "Comment sélectionne-t-on deux plages de cellules non adjacentes ?",
            "options": [
                "Sélectionner la 1ère plage, maintenir la touche Ctrl enfoncée puis sélectionner la 2ème plage",
                "Appuyer sur Suppr",
                "Renommer l'onglet",
                "Cliquer sur Imprimer"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 10,
            "question": "Comment appelle-t-on le petit carré noir au coin inférieur droit de la cellule active ?",
            "options": [
                "La poignée de recopie incrémentée",
                "La barre de formule",
                "La zone de nom",
                "Le bouton Office"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 11,
            "question": "Comment renomme-t-on une feuille de calcul dans un classeur ?",
            "options": [
                "Clic-droit sur l'onglet de la feuille > Renommer",
                "Supprimer la feuille",
                "Écrire dans A1",
                "Changer la couleur de police"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 12,
            "question": "Quelle est la fonction du bouton « Fusionner et centrer » ?",
            "options": [
                "Regrouper plusieurs cellules sélectionnées en une seule et centrer son contenu",
                "Supprimer les valeurs numériques",
                "Créer un graphique en secteurs",
                "Protéger la feuille"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 13,
            "question": "Quelle formule permet de multiplier le contenu de B4 par C4 ?",
            "options": [
                "=B4*C4",
                "B4*C4=",
                "=B4xC4",
                "=SOMME(B4;C4)"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 14,
            "question": "Que signifie =SOMME(B2:B5) ?",
            "options": [
                "Additionner toutes les valeurs de la cellule B2 jusqu'à B5",
                "Additionner uniquement B2 et B5",
                "Diviser B2 par B5",
                "Calculer la moyenne de B2 et B5"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 15,
            "question": "Quel est le résultat de la fonction =MAX(6 ; -6 ; -10) ?",
            "options": [
                "6",
                "-6",
                "-10",
                "0"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 16,
            "question": "Quel est le résultat de la fonction =MIN(56 ; 2000 ; 3 ; 320) ?",
            "options": [
                "3",
                "56",
                "320",
                "2000"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 17,
            "question": "Quel est le résultat de la fonction =PUISSANCE(9 ; 2) ?",
            "options": [
                "81",
                "18",
                "11",
                "7"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 18,
            "question": "Quel est le résultat de la fonction =PRODUIT(3 ; 4 ; 5 ; 2) ?",
            "options": [
                "120",
                "14",
                "60",
                "24"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 19,
            "question": "Que renvoie la fonction =MAJUSCULE(\"maroc\") ?",
            "options": [
                "MAROC",
                "maroc",
                "Maroc",
                "5"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 20,
            "question": "Quelle fonction calcule la moyenne arithmétique d'une plage de cellules ?",
            "options": [
                "MOYENNE",
                "MAX",
                "MIN",
                "PRODUIT"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 21,
            "question": "Qu'est-ce qu'une référence relative (ex: A1) ?",
            "options": [
                "Une référence qui s'adapte automatiquement lors de la recopie d'une formule",
                "Une référence fixe qui ne change jamais",
                "Une erreur de formule",
                "Le nom d'un graphique"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 22,
            "question": "Comment écrit-on la référence absolue de la cellule C3 ?",
            "options": [
                "$C$3",
                "C3$",
                "#C#3",
                "(C3)"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 23,
            "question": "Que se passe-t-il sur un graphique Excel si l'on modifie les données sources du tableau ?",
            "options": [
                "Le graphique se met à jour automatiquement car il est lié dynamiquement aux données",
                "Le graphique est supprimé",
                "Le graphique reste figé avec les anciennes valeurs",
                "Excel affiche une erreur"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 24,
            "question": "Dans quel onglet insère-t-on un graphique sous Excel ?",
            "options": [
                "Onglet Insertion, groupe Graphiques",
                "Onglet Fichier",
                "Onglet Affichage",
                "Onglet Révision"
            ],
            "reponse": 0,
            "points": 1
        },
        {
            "id": 25,
            "question": "Quel type de graphique représente les données sous forme de parts d'un cercle ?",
            "options": [
                "Secteurs",
                "Histogramme",
                "Courbes",
                "Barres"
            ],
            "reponse": 0,
            "points": 1
        }
    ]
}

# 2. Code JS partagé pour charger dynamiquement quiz.json
QUIZ_LOADER_JS = """let currentQuestions = [];
let userAnswers = {};

async function chargerQuiz() {
  const pathParts = window.location.pathname.split('/').filter(Boolean);
  const moduleFolder = decodeURIComponent(pathParts[pathParts.length - 2] || 'systeme_ex');
  const storageKey = `quiz_override_${moduleFolder}`;

  try {
    const response = await fetch('data/quiz.json?t=' + Date.now());
    const data = await response.json();
    let questions = data.questions || [];

    const savedOverride = localStorage.getItem(storageKey);
    if (savedOverride) {
      questions = JSON.parse(savedOverride);
    }

    currentQuestions = questions;
    if (typeof afficherQuestions === 'function') {
      afficherQuestions(currentQuestions);
    }
  } catch (error) {
    console.error("Erreur de chargement du quiz:", error);
  }
}

document.addEventListener("DOMContentLoaded", chargerQuiz);
"""

TITRES_MODULES = {
    "systeme_ex": "QCM - Système d'exploitation (Module 2)",
    "Word": "QCM - Traitement de texte : Microsoft Word (Module 2)",
    "Excel": "QCM - Tableur : Microsoft Excel (Module 2)"
}

def appliquer_modifications(base_dir="www/Module 2"):
    if not os.path.exists(base_dir):
        print(f"Erreur : Le dossier '{base_dir}' est introuvable. Vérifiez l'emplacement de fix.py.")
        return

    # Création du dossier js partagé dans Module 2
    js_dir = os.path.join(base_dir, "js")
    os.makedirs(js_dir, exist_ok=True)
    loader_path = os.path.join(js_dir, "quiz-loader.js")
    with open(loader_path, "w", encoding="utf-8") as f:
        f.write(QUIZ_LOADER_JS)
    print(f"[OK] Script JS créé : {loader_path}")

    # Parcours des 3 sous-dossiers
    for folder, questions in QUIZ_DATA.items():
        mod_path = os.path.join(base_dir, folder)
        if not os.path.exists(mod_path):
            print(f"[ATTENTION] Dossier manquant : {mod_path}")
            continue

        # A. Générer data/quiz.json
        data_dir = os.path.join(mod_path, "data")
        os.makedirs(data_dir, exist_ok=True)
        json_path = os.path.join(data_dir, "quiz.json")
        payload = {
            "module": "Module 2",
            "theme": folder,
            "total_questions": len(questions),
            "questions": questions
        }
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
        print(f"[OK] Fichier JSON généré ({len(questions)} questions) : {json_path}")

        # B. Modifier index.html (Titre + liaison quiz-loader.js)
        html_path = os.path.join(mod_path, "index.html")
        if os.path.exists(html_path):
            with open(html_path, "r", encoding="utf-8") as f:
                html = f.read()

            nouveau_titre = TITRES_MODULES[folder]
            html = re.sub(r"<title>.*?</title>", f"<title>{nouveau_titre}</title>", html, flags=re.DOTALL)

            if "../js/quiz-loader.js" not in html:
                html = html.replace("</body>", '  <script src="../js/quiz-loader.js"></script>\n</body>')

            with open(html_path, "w", encoding="utf-8") as f:
                f.write(html)
            print(f"[OK] Page HTML mise à jour : {html_path}")
        else:
            print(f"[INFO] Pas de index.html trouvé dans {mod_path}")

if __name__ == "__main__":
    appliquer_modifications()