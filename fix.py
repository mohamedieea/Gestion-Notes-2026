import re
import shutil
from pathlib import Path

# ==============================================================================
# 1. مسار مجلد www داخل مشروعك
# ==============================================================================
BASE_WWW = Path(r"C:\Users\mohamed\Documents\GitHub\Gestion-Notes-2026\www")

TITRES_MODULES = {
    "OS": "Auto-évaluation : Système d'exploitation (Windows)",
    "WORD": "Auto-évaluation : Traitement de texte (Microsoft Word)",
    "EXCEL": "Auto-évaluation : Tableur (Microsoft Excel)",
}

# ==============================================================================
# 2. بنك الأسئلة المستخرج من الدروس وملفات TP1..TP5 (25 سؤالاً لكل محور)
# ==============================================================================
BANQUE_QUESTIONS = {
    "OS": [
        ("Quel est le rôle principal d'un système d'exploitation ?",
         ["*Gérer les ressources matérielles et logicielles de l'ordinateur", "Créer des tableaux de calcul", "Saisir et mettre en forme des lettres"]),
        ("Un ordinateur peut-il fonctionner sans système d'exploitation ?",
         ["*Non, il ne peut pas fonctionner sans système d'exploitation", "Oui, s'il possède une imprimante", "Oui, uniquement avec Microsoft Word"]),
        ("Que signifie la caractéristique « Multitâche » d'un système d'exploitation ?",
         ["*Exécuter plusieurs programmes en même temps", "Gérer un seul programme à la fois", "Permettre un seul utilisateur sur le PC"]),
        ("Que signifie un système « Multiutilisateurs » ?",
         ["*Capable de gérer simultanément les travaux de plusieurs utilisateurs", "Fonctionne sans écran ni clavier", "Ne supporte qu'un seul dossier"]),
        ("Lequel de ces systèmes d'exploitation est monotâche et mono-utilisateur (16 bits) ?",
         ["*MS-DOS", "Windows 10", "Linux"]),
        ("Comment appelle-t-on l'écran principal qui s'affiche une fois Windows démarré ?",
         ["*Le bureau", "La corbeille", "Le volet de navigation"]),
        ("Où se situe généralement la barre des tâches sous Windows ?",
         ["*Au bas de l'écran", "Au centre de la fenêtre", "Dans le menu contextuel"]),
        ("Que contient la barre des tâches à son extrémité gauche ?",
         ["*Le bouton Démarrer", "L'horloge système", "La corbeille"]),
        ("Qu'est-ce qu'une icône sous Windows ?",
         ["*Un symbole graphique représentant une application, un dossier ou un fichier", "Une touche du clavier", "Un câble réseau"]),
        ("Quel outil permet de naviguer et gérer les dossiers et fichiers sous Windows ?",
         ["*L'Explorateur Windows", "Le Bloc-notes", "Paint"]),
        ("Quel raccourci clavier permet d'ouvrir rapidement l'Explorateur Windows ?",
         ["*Touche Windows + E", "Ctrl + Z", "Alt + F4"]),
        ("Dans l'Explorateur Windows, que représente le volet de gauche ?",
         ["*L'arborescence des dossiers et lecteurs", "Le contenu détaillé du fichier texte", "La corbeille uniquement"]),
        ("Qu'est-ce qu'un fichier informatique ?",
         ["*Un ensemble complet d'informations nommé et enregistré par l'utilisateur", "Un espace vide sur le disque dur", "Un périphérique de sortie"]),
        ("Qu'est-ce qu'un dossier (répertoire) ?",
         ["*Un espace permettant de regrouper des fichiers et d'autres dossiers", "Une extension de fichier image", "Un programme de démarrage"]),
        ("Quelle extension correspond à un fichier programme exécutable (application) ?",
         ["*.exe", "*.jpg", "*.docx"]),
        ("Dans le chemin « C:\\Doc_Info\\MesPhotos\\dessin1.jpg », que représente « C: » ?",
         ["*La racine (le disque local)", "Le nom du fichier", "L'extension"]),
        ("Dans le chemin « C:\\Doc_Info\\MesPhotos\\dessin1.jpg », quel est le nom du fichier ?",
         ["*dessin1.jpg", "MesPhotos", "Doc_Info"]),
        ("Comment ouvre-t-on le menu contextuel sur un espace vide pour créer un dossier ?",
         ["*Avec un clic droit de la souris", "Avec un double-clic gauche", "En appuyant sur Échap"]),
        ("Quelle touche maintient-on pour sélectionner plusieurs éléments consécutifs ?",
         ["*Maj (Shift)", "Ctrl", "Espace"]),
        ("Quelle touche maintient-on pour sélectionner plusieurs éléments non consécutifs ?",
         ["*Ctrl", "Maj (Shift)", "Entrée"]),
        ("Que permet la commande « Restaurer » dans la Corbeille ?",
         ["*Récupérer un élément supprimé vers son emplacement d'origine", "Supprimer définitivement tous les fichiers", "Renommer le disque dur"]),
        ("Que fait la commande « Vider la corbeille » ?",
         ["*Supprime définitivement les éléments et libère de l'espace disque", "Restaure tous les dossiers", "Copie les fichiers sur le bureau"]),
        ("Quel raccourci clavier permet de copier un fichier ou dossier sélectionné ?",
         ["*Ctrl + C", "Ctrl + X", "Ctrl + V"]),
        ("Quel raccourci clavier permet de déplacer (couper) un élément sélectionné ?",
         ["*Ctrl + X", "Ctrl + C", "Ctrl + Z"]),
        ("Quel raccourci clavier permet d'annuler la dernière opération effectuée ?",
         ["*Ctrl + Z", "Ctrl + V", "Ctrl + A"]),
    ],
    "WORD": [
        ("Qu'est-ce qu'un logiciel de traitement de texte (texteur) ?",
         ["*Un logiciel d'application permettant d'élaborer et mettre en forme un document texte", "Un système d'exploitation réseau", "Un logiciel de calcul matriciel"]),
        ("Lequel de ces logiciels est un texteur ?",
         ["*Microsoft Office Word", "Microsoft Excel", "WinRAR"]),
        ("Sous Word, comment appelle-t-on le grand espace blanc où l'on saisit le texte ?",
         ["*La zone de rédaction", "La barre d'état", "La barre de formules"]),
        ("Quelles informations affiche la barre d'état en bas de la fenêtre Word ?",
         ["*Le numéro de page, le nombre de mots et le zoom", "Les formules mathématiques", "L'arborescence des disques"]),
        ("Par défaut, quels boutons contient la barre d'outils Accès rapide ?",
         ["*Enregistrer, Annuler et Répéter", "Couper, Copier et Coller", "Gras, Italique et Souligné"]),
        ("Quelle touche du clavier permet de créer un nouveau paragraphe sous Word ?",
         ["*Entrée", "Espace", "Tabulation"]),
        ("Comment sélectionner rapidement un seul mot dans un document Word ?",
         ["*Faire un double-clic sur le mot", "Cliquer trois fois dans la marge", "Appuyer sur Suppr"]),
        ("Comment sélectionner tout le contenu d'un document Word avec le clavier ?",
         ["*Ctrl + A", "Ctrl + C", "Ctrl + F"]),
        ("Quelle combinaison de touches permet de déplacer (couper puis coller) un bloc de texte ?",
         ["*Ctrl + X puis Ctrl + V", "Ctrl + C puis Ctrl + V", "Ctrl + Z puis Ctrl + Y"]),
        ("Sous Word, comment sont signalées les fautes d'orthographe ?",
         ["*Par un soulignement ondulé rouge", "Par un soulignement ondulé vert", "Par un surlignage jaune"]),
        ("Sous Word, comment sont signalées les erreurs de grammaire ?",
         ["*Par un soulignement ondulé vert (ou bleu)", "Par un soulignement rouge", "Par une bordure double"]),
        ("Dans quel groupe de l'onglet Accueil trouve-t-on la police, la taille, Gras et Couleur ?",
         ["*Groupe Police", "Groupe Paragraphe", "Groupe Illustrations"]),
        ("Dans TP1, quelle option permet de décaler uniquement la première ligne d'un paragraphe (ex: 5 cm) ?",
         ["*Retrait de 1ère ligne", "Retrait suspendu", "Interligne double"]),
        ("Dans TP1, quel retrait décale toutes les lignes d'un paragraphe sauf la première ?",
         ["*Retrait suspendu", "Retrait de 1ère ligne", "Espacement avant"]),
        ("À quoi sert le bouton « Reproduire la mise en forme » (Pinceau) dans le groupe Presse-papiers ?",
         ["*Copier la mise en forme d'un texte vers un autre texte", "Supprimer toutes les bordures", "Insérer une image clipart"]),
        ("Qu'est-ce qu'une cellule dans un tableau Word (TP2) ?",
         ["*L'intersection d'une ligne et d'une colonne", "Une page entière", "Un saut de section"]),
        ("Dans TP2 et TP3, quelle opération permet de regrouper plusieurs cellules en une seule ?",
         ["*Fusionner les cellules", "Fractionner le tableau", "Appliquer une lettrine"]),
        ("Dans TP2, quels onglets apparaissent pour mettre en forme un tableau sélectionné ?",
         ["*Création et Disposition", "Publipostage et Révision", "Affichage et Développeur"]),
        ("Dans TP3 et TP4, dans quel onglet insère-t-on un tableau, une image, une forme ou un SmartArt ?",
         ["*Insertion", "Mise en page", "Accueil"]),
        ("À quoi sert un graphique SmartArt dans Word (TP4) ?",
         ["*Représenter visuellement des informations sous forme de diagramme ou hiérarchie", "Corriger l'orthographe", "Compresser le document"]),
        ("Dans TP5, quelle fonctionnalité permet d'afficher une grande lettre majuscule au début d'un paragraphe ?",
         ["*La lettrine", "Le filigrane", "L'en-tête"]),
        ("Dans TP5, dans quel onglet peut-on disposer un paragraphe sur trois colonnes ?",
         ["*Mise en page", "Révision", "Insertion"]),
        ("Dans TP5, quel outil permet d'insérer une formule mathématique complexe dans Word ?",
         ["*Équation (onglet Insertion)", "WordArt", "Puces et numéros"]),
        ("Qu'est-ce qu'un filigrane dans un document Word (TP5) ?",
         ["*Un texte ou une image en arrière-plan pâle sur les pages", "Le titre principal en gras", "La bordure inférieure d'un tableau"]),
        ("Dans TP5, que faut-il appliquer aux titres (Titre 1, Titre 2...) pour générer automatiquement une Table des matières ?",
         ["*Les styles de titres hiérarchiques", "Une trame de fond jaune", "Un alignement à droite"]),
    ],
    "EXCEL": [
        ("Qu'est-ce qu'un tableur (chiffrier) comme Microsoft Excel ?",
         ["*Un logiciel d'application destiné à créer et utiliser des tableaux de calcul", "Un logiciel de traitement de texte", "Un utilitaire de compression de fichiers"]),
        ("Comment appelle-t-on un fichier créé avec Microsoft Excel ?",
         ["*Un classeur", "Un document texte", "Une diapositive"]),
        ("De quoi est composé un classeur Excel ?",
         ["*De plusieurs feuilles de calcul", "D'un seul paragraphe", "De dossiers système"]),
        ("Qu'est-ce qu'une cellule dans une feuille de calcul Excel ?",
         ["*L'intersection d'une ligne et d'une colonne", "La barre de titre du classeur", "L'onglet Insertion"]),
        ("Quelle est la référence correcte d'une cellule située à la colonne B et la ligne 4 ?",
         ["*B4", "4B", "B:4"]),
        ("Où s'affiche la référence de la cellule active (ex: A2) dans l'interface d'Excel ?",
         ["*Dans la zone de référence (Zone Nom)", "Dans la barre d'état", "Dans l'onglet Affichage"]),
        ("À quoi sert le petit carré noir situé au coin inférieur droit d'une cellule sélectionnée ?",
         ["*La recopie incrémentée (poignée de recopie)", "La suppression de la feuille", "L'impression du classeur"]),
        ("Comment sélectionner deux plages de cellules non adjacentes dans Excel ?",
         ["*Sélectionner la 1ère plage, maintenir Ctrl et sélectionner la 2ème", "Maintenir la touche Échap", "Double-cliquer sur la barre de formules"]),
        ("Dans l'onglet Accueil, à quoi sert le bouton « Fusionner et centrer » ?",
         ["*Regrouper plusieurs cellules en une seule et centrer son contenu", "Calculer la somme automatique", "Ajouter des décimales"]),
        ("Par quel caractère commence obligatoirement toute formule ou fonction dans Excel ?",
         ["*Le signe égal (=)", "Le signe plus (+)", "Le symbole dollar ($)"]),
        ("Quelle formule permet de calculer le produit des cellules B4 et C4 (Atelier 3) ?",
         ["*=B4*C4", "=B4xC4", "B4*C4"]),
        ("Quelle est la syntaxe générale d'une fonction prédéfinie dans Excel ?",
         ["*=Nom_Fonction(argument1 ; argument2 ; ...)", "Nom_Fonction[argument1, argument2]", "=Fonction = argument1"]),
        ("Que signifie l'écriture « B2:B5 » dans la fonction =SOMME(B2:B5) ?",
         ["*La plage de cellules allant de B2 jusqu'à B5", "Uniquement les cellules B2 et B5", "La division de B2 par B5"]),
        ("Quelle fonction permet de calculer la moyenne des notes de la plage B4:B8 (Atelier 6) ?",
         ["*=MOYENNE(B4:B8)", "=SOMME(B4:B8)", "=MAX(B4:B8)"]),
        ("Quel résultat renvoie la fonction =MAX(17 ; 25 ; 900 ; 4) ?",
         ["*900", "4", "17"]),
        ("Quel résultat renvoie la fonction =MIN(56 ; 2000 ; 3 ; 320) ?",
         ["*3", "56", "2000"]),
        ("Quel résultat renvoie la fonction =PUISSANCE(9 ; 2) ?",
         ["*81", "18", "11"]),
        ("Quelle fonction permet d'afficher la date du jour automatiquement ?",
         ["*=AUJOURDHUI()", "=MAJUSCULE()", "=PI()"]),
        ("Dans l'Atelier 6, quelle fonction utilise-t-on pour afficher une mention selon la note de l'élève ?",
         ["*=SI(condition ; valeur_si_vrai ; valeur_si_faux)", "=PRODUIT(...)", "=RACINE(...)"]),
        ("Si on recopie la formule relative « =A1+A2 » de A3 vers C3, que devient-elle ?",
         ["*=C1+C2", "=A1+A2", "=B1+B2"]),
        ("Qu'est-ce qu'une référence absolue dans Excel (Atelier 7) ?",
         ["*Une adresse fixe précédée du symbole $ (ex: $C$3) qui ne change pas lors de la recopie", "Une cellule contenant du texte", "Une formule sans signe égal"]),
        ("Dans l'Atelier 7, si on recopie « =D2*$C$3 » de D4 vers E4, quelle formule obtient-on ?",
         ["*=E2*$C$3", "=E2*$D$3", "=D2*$C$4"]),
        ("Dans l'exercice 2 du cours, que renvoie la formule =SI(A1=5 ; 1 ; 2) si A1 vaut 10 ?",
         ["*2", "1", "5"]),
        ("Dans quel onglet insère-t-on un graphique (Histogramme, Secteurs, Courbe) dans Excel (Atelier 8) ?",
         ["*Insertion", "Formules", "Données"]),
        ("Que se passe-t-il sur un graphique Excel lorsque l'on modifie les valeurs du tableau source ?",
         ["*Le graphique se met à jour automatiquement", "Le graphique est supprimé", "Il faut recréer tout le classeur"]),
    ],
}


def construire_xml_page(idx: int, total_q: int, question: str, choices: list[str]) -> str:
    choices_str = ";".join(choices)
    next_page = idx + 1
    return (
        f'<?xml version="1.0" encoding="UTF-8"?><d>'
        f'<fond><data><![CDATA[images/backbase-v2.png]]></data></fond>'
        f'<fond2><data><![CDATA[images/secondbackbase-v2.png]]></data></fond2>'
        f'<prefond><data><![CDATA[images/backbase-v2.png]]></data></prefond>'
        f'<title><n>{idx}</n><data><![CDATA[]]></data></title>'
        f'<transition><data><![CDATA[Direct]]></data></transition>'
        f'<messagefalse><data><![CDATA[Réponse incorrecte !]]></data></messagefalse>'
        f'<scriptdiapo><data><![CDATA[]]></data></scriptdiapo>'
        f'<scriptloop><data><![CDATA[]]></data></scriptloop>'
        f'<nbpages><data>28</data></nbpages>'
        f'<domainesliste><data><![CDATA[G&eacute;n&eacute;ral||||||||||||||||||||]]></data></domainesliste>'
        f'<bq><d></d></bq><param><d><![CDATA[central ]]></d></param>'
        f'<pq><d>0</d></pq><pddf><ddf>0</ddf></pddf><swt><d>0</d></swt>'
        f'<progsave><d></d><cp></cp></progsave><cadre><data>0</data></cadre>'
        f'<header><data>0</data></header><footer><data>0</data></footer><tunik><d>0</d></tunik>'
        f'<bloc><type>material-top-bar</type><ids></ids><st></st><x>-1</x><y>-1</y><w>964</w><h>30</h>'
        f'<x2>-1</x2><y2>-1</y2><w2>484</w2><h2>70</h2><o>0</o><o2>0</o2><acl>0</acl><pp>0</pp>'
        f'<an>1</an><de>0</de><di>0</di><dedi>0</dedi><domaine>0</domaine><text><![CDATA[]]></text>'
        f'<data><![CDATA[]]></data><color>#000000</color><selectcolor>#007CB9</selectcolor><ind>2</ind></bloc>'
        f'<bloc><type>img</type><src>images/2015x2014x7x1x15x8x28xpicto_instructions.png</src>'
        f'<ids></ids><st></st><x>14</x><y>72</y><w>40</w><h>40</h><x2>3</x2><y2>256</y2><w2>40</w2><h2>40</h2>'
        f'<o>0</o><o2>0</o2><acl>0</acl><pp>0</pp><an>1</an><de>0</de><di>0</di><dedi>0</dedi>'
        f'<cssadd></cssadd><ind>1</ind><field1></field1><field2>Turquoise</field2><contenu7></contenu7></bloc>'
        f'<bloc><type>text</type><fts>24</fts><fts2>18</fts2><ids></ids><st></st>'
        f'<x>14</x><y>112</y><w>923</w><h>52</h><x2>46</x2><y2>254</y2><w2>402</w2><h2>42</h2>'
        f'<o>0</o><o2>0</o2><acl>0</acl><pp>0</pp><an>1</an><de>0</de><di>0</di><dedi>0</dedi>'
        f'<text><![CDATA[<p><font color=blue><b>{question}</b></font></p>]]></text>'
        f'<contentpath></contentpath><contentpathsecond></contentpathsecond>'
        f'<color>#000000</color><align>LeftCenter</align><css>border: solid 0px #7B7B7B;</css><ind>1</ind></bloc>'
        f'<bloc><type>text</type><fts>36</fts><fts2>18</fts2><ids></ids><st></st>'
        f'<x>52</x><y>62</y><w>140</w><h>42</h><x2>46</x2><y2>254</y2><w2>402</w2><h2>42</h2>'
        f'<o>0</o><o2>0</o2><acl>0</acl><pp>0</pp><an>1</an><de>0</de><di>0</di><dedi>0</dedi>'
        f'<text><![CDATA[<B><font color=#ff0080 size=3 face=Calibri>[ {idx}/{total_q} ]</font></B>]]></text>'
        f'<contentpath></contentpath><contentpathsecond></contentpathsecond>'
        f'<color>#000000</color><align>LeftCenter</align><css>border: solid 0px #7B7B7B;</css><ind>1</ind></bloc>'
        f'<bloc><type>qcm</type><theme>barre</theme><fts>20</fts><fts2>18</fts2>'
        f'<note>1</note><negnote>0</negnote><remarque><![CDATA[]]></remarque>'
        f'<ids>QCM_Q{idx}</ids><st></st><x>40</x><y>190</y><w>820</w><h>210</h>'
        f'<x2>15</x2><y2>240</y2><w2>450</w2><h2>210</h2><o>0</o><o2>0</o2><acl>0</acl>'
        f'<pp>0</pp><boite>matgreen</boite><an>1</an><de>0</de><di>0</di><dedi>0</dedi>'
        f'<domaine>0</domaine><contenu2>51</contenu2><contenu3><![CDATA[{question}]]></contenu3>'
        f'<contenu4><![CDATA[29]]></contenu4><contenu8>0</contenu8><o4>0</o4>'
        f'<text><![CDATA[{choices_str}]]></text><color>#000000</color>'
        f'<border><![CDATA[#D8D8D8|White]]></border><selectcolor>#BCF5A9</selectcolor><ind>1</ind></bloc>'
        f'<bloc><type>timer</type><fts>40</fts><fts2>40</fts2><color>#000000</color>'
        f'<ids></ids><st></st><x>888</x><y>30</y><w>46</w><h>46</h><x2>217</x2><y2>30</y2><w2>46</w2><h2>46</h2>'
        f'<o>0</o><o2>0</o2><acl>0</acl><pp>0</pp><boite>b</boite><an>1</an><de>0</de><di>0</di><dedi>0</dedi>'
        f'<domaine>0</domaine><url>data/page{next_page}.xml</url><text><![CDATA[60000]]></text>'
        f'<contenu4><![CDATA[]]></contenu4><ind>1</ind><align>LeftTop</align><css>border: solid 0px #808080;</css></bloc>'
        f'<bloc><type>material-button</type><ids></ids>'
        f'<st><![CDATA[ onMouseDown="LaScr=true;if(LaScr&&LUDI.pageIsOk()){{alertm(\'correcte\');LUDI.timeNextPage(1);}}if(LaScr&&!LUDI.pageIsOk()){{alertm(\'incorrecte\');LUDI.timeNextPage(1);}}LUDI.waitReset();" ]]></st>'
        f'<x>888</x><y>646</y><w>56</w><h>56</h><x2>410</x2><y2>712</y2><w2>56</w2><h2>56</h2>'
        f'<o>0</o><o2>0</o2><acl>0</acl><pp>0</pp><an>1</an><de>0</de><di>0</di><dedi>0</dedi>'
        f'<domaine>0</domaine><text><![CDATA[]]></text><contenu2><![CDATA[mat-right.png]]></contenu2>'
        f'<data><![CDATA[]]></data><color>White</color><selectcolor>#004A53</selectcolor><ind>3</ind></bloc>'
        f'<bloc><type>text</type><fontsize>13</fontsize><x>-2</x><y>-2</y><w>230</w><h>28</h>'
        f'<x2>-2</x2><y2>-2</y2><w2>230</w2><h2>28</h2><align>Center</align>'
        f'<text><![CDATA[Lycée bnou alyassamine / quiz_Info]]></text><data></data><src></src>'
        f'<color>white</color><css>background-color:#0489B1;border:solid 0px black;border-radius:2px;</css>'
        f'<ind>4</ind><cssadd></cssadd><an>3</an><de>2500</de><domaine></domaine></bloc></d>'
    )


def echapper_pour_js(xml_str: str) -> str:
    return xml_str.replace("\\", "\\\\").replace('"', '\\"')


def trouver_fichiers_page_js(base_www: Path) -> list[Path]:
    if not base_www.exists():
        return []
    return [
        p for p in base_www.rglob("page.js")
        if not p.name.endswith(".bak") and ".git" not in p.parts
    ]


def determiner_type_module(page_js: Path, contenu_js: str) -> str:
    chemin_str = f"{page_js.parent} {contenu_js[:4000]}".lower()
    if any(k in chemin_str for k in ["excel", "tableur", "module2", "module 2", "m2"]):
        return "EXCEL"
    if any(k in chemin_str for k in ["word", "traitement", "texte", "module3", "module 3", "m3"]):
        return "WORD"
    if any(k in chemin_str for k in ["systeme", "système", "exploitation", "windows", "os", "module1", "module 1", "m1"]):
        return "OS"
    return "EXCEL"


def mettre_a_jour_fichier(page_js: Path, code_module: str):
    titre = TITRES_MODULES[code_module]
    questions = BANQUE_QUESTIONS[code_module]
    data_dir = page_js.parent.parent / "data" if page_js.parent.name == "javascript" else page_js.parent / "data"

    backup_js = page_js.with_suffix(".js.bak")
    if not backup_js.exists():
        shutil.copy2(page_js, backup_js)

    contenu_js = page_js.read_text(encoding="utf-8", errors="replace")
    contenu_js = re.sub(r"Auto-&eacute;valuation en système informatique", titre, contenu_js)

    data_dir.mkdir(parents=True, exist_ok=True)
    total_q = len(questions)

    for idx, (question, choices) in enumerate(questions, start=1):
        xml_brut = construire_xml_page(idx, total_q, question, choices)
        (data_dir / f"page{idx}.xml").write_text(xml_brut, encoding="utf-8")

        xml_js = echapper_pour_js(xml_brut)
        pattern = re.compile(rf'(poff\[{idx}\]\s*=\s*")(.*?)("\s*;)', re.DOTALL)
        if pattern.search(contenu_js):
            contenu_js = pattern.sub(lambda m: f"{m.group(1)}{xml_js}{m.group(3)}", contenu_js, count=1)

    page_js.write_text(contenu_js, encoding="utf-8")
    print(f"[OK] {code_module} -> {page_js} ({total_q} questions)")


if __name__ == "__main__":
    fichiers = trouver_fichiers_page_js(BASE_WWW)
    if not fichiers:
        print(f"[ERREUR] Aucun fichier page.js trouvé dans : {BASE_WWW}")
        print("Vérifie le chemin BASE_WWW ou les noms des dossiers dans www.")
    else:
        for f in fichiers:
            txt = f.read_text(encoding="utf-8", errors="replace")
            mod_code = determiner_type_module(f, txt)
            mettre_a_jour_fichier(f, mod_code)