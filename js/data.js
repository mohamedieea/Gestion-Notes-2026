const STORAGE_KEY = "gestion_notes_ibn_alyassamine_v8";

const DEFAULT_CONFIG = {
  etablissement: "Lycée Ibn Al-Yassamine",
  annee_scolaire: "2026/2027",
  matiere: "Informatique",
  professeur: "ELYAAG",
  password_tp: "2412",
  classes: [
    "TCSF-1",
    "TCSF-2",
    "TCSF-3",
    "TCSF-4",
    "TCSF-5",
    "TCSF-6",
    "TCSF-7",
    "TCSF-8",
    "TCSF-9",
    "TCSF-10"
  ],
  nb_postes_tp: 21
};
// ==============================================================================
// DICTIONNAIRE OFFICIEL DES SÉANCES (Troncs Communs - 4 Modules, 1 séance = 1h)
// ==============================================================================
const DEFAULT_DICTIONNAIRE_SEANCES = [
  // ============================================================================
  // MODULE 1 : GÉNÉRALITÉS SUR LES SYSTÈMES INFORMATIQUES (8h cours + 2h éval = 10h)
  // ============================================================================
  { id: "M1-C1-S1", module: "Module 1 : Généralités sur les systèmes informatiques", titre: "Définitions et vocabulaire de base (1h) — Séance 1/2", contenu: "Définition de l'information et du traitement automatique." },
  { id: "M1-C1-S2", module: "Module 1 : Généralités sur les systèmes informatiques", titre: "Définitions et vocabulaire de base (1h) — Séance 2/2", contenu: "Système informatique et unités de mesure." },
  { id: "M1-C2-S1", module: "Module 1 : Généralités sur les systèmes informatiques", titre: "Structure de base d'un ordinateur (1h) — Séance 1/4", contenu: "Schéma fonctionnel et circulation des données." },
  { id: "M1-C2-S2", module: "Module 1 : Généralités sur les systèmes informatiques", titre: "Structure de base d'un ordinateur (1h) — Séance 2/4", contenu: "Classification des périphériques." },
  { id: "M1-C2-S3", module: "Module 1 : Généralités sur les systèmes informatiques", titre: "Structure de base d'un ordinateur (1h) — Séance 3/4", contenu: "L'Unité Centrale de Traitement et mémoires." },
  { id: "M1-C2-S4", module: "Module 1 : Généralités sur les systèmes informatiques", titre: "Structure de base d'un ordinateur (1h) — Séance 4/4", contenu: "Prise en main et synthèse matérielle." },
  { id: "M1-C3-S1", module: "Module 1 : Généralités sur les systèmes informatiques", titre: "Les types de logiciels (1h) — Séance 1/1", contenu: "Logiciels de base et d'application." },
  { id: "M1-C4-S1", module: "Module 1 : Généralités sur les systèmes informatiques", titre: "Domaines d'application (1h) — Séance 1/1", contenu: "Champs d'application de l'informatique." },
  { id: "M1-EV-F1", module: "Module 1 : Généralités sur les systèmes informatiques", titre: "Évaluation formative — Module 1 (1h)", contenu: "Activités de diagnostic et remédiation." },
  { id: "M1-EV-S1", module: "Module 1 : Généralités sur les systèmes informatiques", titre: "Évaluation sommative (Contrôle N°1) (1h)", contenu: "Épreuve écrite de validation." },

  // ============================================================================
  // MODULE 2 : LES LOGICIELS (22h cours + 2h éval = 24h)
  // ============================================================================
  { id: "M2-SE-S1", module: "Module 2 : Les logiciels", titre: "Système d'exploitation (1h) — Séance 1/6", contenu: "Fonctions principales d'un OS." },
  { id: "M2-SE-S2", module: "Module 2 : Les logiciels", titre: "Système d'exploitation (1h) — Séance 2/6", contenu: "Environnement graphique." },
  { id: "M2-SE-S3", module: "Module 2 : Les logiciels", titre: "Système d'exploitation (1h) — Séance 3/6", contenu: "Notions de fichiers et dossiers." },
  { id: "M2-SE-S4", module: "Module 2 : Les logiciels", titre: "Système d'exploitation (1h) — Séance 4/6", contenu: "Gestion et manipulation des répertoires." },
  { id: "M2-SE-S5", module: "Module 2 : Les logiciels", titre: "Système d'exploitation (1h) — Séance 5/6", contenu: "Périphériques et stockage." },
  { id: "M2-SE-S6", module: "Module 2 : Les logiciels", titre: "Système d'exploitation (1h) — Séance 6/6", contenu: "TP de synthèse sur l'organisation." },
  { id: "M2-TT-S1", module: "Module 2 : Les logiciels", titre: "Traitement de texte (1h) — Séance 1/10", contenu: "Découverte de l'environnement." },
  { id: "M2-TT-S2", module: "Module 2 : Les logiciels", titre: "Traitement de texte (1h) — Séance 2/10", contenu: "Saisie et correction." },
  { id: "M2-TT-S3", module: "Module 2 : Les logiciels", titre: "Traitement de texte (1h) — Séance 3/10", contenu: "Mise en forme des caractères." },
  { id: "M2-TT-S4", module: "Module 2 : Les logiciels", titre: "Traitement de texte (1h) — Séance 4/10", contenu: "Mise en forme des paragraphes." },
  { id: "M2-TT-S5", module: "Module 2 : Les logiciels", titre: "Traitement de texte (1h) — Séance 5/10", contenu: "Listes et structuration." },
  { id: "M2-TT-S6", module: "Module 2 : Les logiciels", titre: "Traitement de texte (1h) — Séance 6/10", contenu: "Insertion de tableaux." },
  { id: "M2-TT-S7", module: "Module 2 : Les logiciels", titre: "Traitement de texte (1h) — Séance 7/10", contenu: "Insertion d'images et objets." },
  { id: "M2-TT-S8", module: "Module 2 : Les logiciels", titre: "Traitement de texte (1h) — Séance 8/10", contenu: "Mise en page et impression." },
  { id: "M2-TT-S9", module: "Module 2 : Les logiciels", titre: "Traitement de texte (1h) — Séance 9/10", contenu: "Atelier pratique problématisé." },
  { id: "M2-TT-S10", module: "Module 2 : Les logiciels", titre: "Traitement de texte (1h) — Séance 10/10", contenu: "Évaluation pratique." },
  { id: "M2-TB-S1", module: "Module 2 : Les logiciels", titre: "Tableur (1h) — Séance 1/6", contenu: "Interface et structure." },
  { id: "M2-TB-S2", module: "Module 2 : Les logiciels", titre: "Tableur (1h) — Séance 2/6", contenu: "Saisie et adressage." },
  { id: "M2-TB-S3", module: "Module 2 : Les logiciels", titre: "Tableur (1h) — Séance 3/6", contenu: "Formules de calcul." },
  { id: "M2-TB-S4", module: "Module 2 : Les logiciels", titre: "Tableur (1h) — Séance 4/6", contenu: "Fonctions prédéfinies." },
  { id: "M2-TB-S5", module: "Module 2 : Les logiciels", titre: "Tableur (1h) — Séance 5/6", contenu: "Représentation graphique." },
  { id: "M2-TB-S6", module: "Module 2 : Les logiciels", titre: "Tableur (1h) — Séance 6/6", contenu: "TP de synthèse sur tableur." },
  { id: "M2-EV-F1", module: "Module 2 : Les logiciels", titre: "Évaluation formative — Module 2 (1h)", contenu: "Entraînement sur machine." },
  { id: "M2-EV-S1", module: "Module 2 : Les logiciels", titre: "Évaluation sommative — Module 2 (1h)", connexe: "Épreuve pratique." },

  // ============================================================================
  // MODULE 3 : ALGORITHMIQUE ET PROGRAMMATION (16h cours + 2h éval = 18h)
  // ============================================================================
  { id: "M3-AL-S1", module: "Module 3 : Algorithmique et programmation", titre: "Notion d'algorithme (1h) — Séance 1/4", contenu: "Démarche algorithmique." },
  { id: "M3-AL-S2", module: "Module 3 : Algorithmique et programmation", titre: "Notion d'algorithme (1h) — Séance 2/4", contenu: "Constantes et variables." },
  { id: "M3-AL-S3", module: "Module 3 : Algorithmique et programmation", titre: "Notion d'algorithme (1h) — Séance 3/4", contenu: "Types de données." },
  { id: "M3-AL-S4", module: "Module 3 : Algorithmique et programmation", titre: "Notion d'algorithme (1h) — Séance 4/4", contenu: "Structure générale." },
  { id: "M3-SC-S1", module: "Module 3 : Algorithmique et programmation", titre: "Instructions de base (1h) — Séance 1/6", contenu: "Lecture, écriture, affectation." },
  { id: "M3-SC-S2", module: "Module 3 : Algorithmique et programmation", titre: "Structure séquentielle (1h) — Séance 2/6", contenu: "Opérateurs algébriques." },
  { id: "M3-SC-S3", module: "Module 3 : Algorithmique et programmation", titre: "Structure sélective simple (1h) — Séance 3/6", contenu: "Condition Si...Alors." },
  { id: "M3-SC-S4", module: "Module 3 : Algorithmique et programmation", titre: "Structures imbriquées (1h) — Séance 4/6", contenu: "Selon...Faire." },
  { id: "M3-SC-S5", module: "Module 3 : Algorithmique et programmation", titre: "Résolution de problèmes (1h) — Séance 5/6", contenu: "Pratique des conditions." },
  { id: "M3-SC-S6", module: "Module 3 : Algorithmique et programmation", titre: "Synthèse algorithmique (1h) — Séance 6/6", contenu: "Rigueur et indentation." },
  { id: "M3-LP-S1", module: "Module 3 : Algorithmique et programmation", titre: "Langages de programmation (1h) — Séance 1/6", contenu: "Notion de programme et compilation." },
  { id: "M3-LP-S2", module: "Module 3 : Algorithmique et programmation", titre: "Environnement de programmation (1h) — Séance 2/6", contenu: "Prise en main de l'IDE." },
  { id: "M3-LP-S3", module: "Module 3 : Algorithmique et programmation", titre: "Transcription séquentielle (1h) — Séance 3/6", contenu: "Coder les séquences." },
  { id: "M3-LP-S4", module: "Module 3 : Algorithmique et programmation", titre: "Transcription conditionnelle (1h) — Séance 4/6", contenu: "Coder les alternatives." },
  { id: "M3-LP-S5", module: "Module 3 : Algorithmique et programmation", titre: "Travaux pratiques (1h) — Séance 5/6", contenu: "Exécution et débogage." },
  { id: "M3-LP-S6", module: "Module 3 : Algorithmique et programmation", titre: "TP de synthèse (1h) — Séance 6/6", contenu: "Projet complet." },
  { id: "M3-EV-F1", module: "Module 3 : Algorithmique et programmation", titre: "Évaluation formative — Module 3 (1h)", contenu: "Diagnostic algorithmique." },
  { id: "M3-EV-S1", module: "Module 3 : Algorithmique et programmation", titre: "Évaluation sommative — Module 3 (1h)", contenu: "Contrôle de programmation." },

  // ============================================================================
  // MODULE 4 : RÉSEAUX ET INTERNET (14h cours + 2h éval = 16h)
  // ============================================================================
  { id: "M4-RI-S1", module: "Module 4 : Réseaux et Internet", titre: "Notion de réseau (1h) — Séance 1/4", contenu: "Introduction aux réseaux." },
  { id: "M4-RI-S2", module: "Module 4 : Réseaux et Internet", titre: "Typologie des réseaux (1h) — Séance 2/4", contenu: "LAN, MAN, WAN." },
  { id: "M4-RI-S3", module: "Module 4 : Réseaux et Internet", titre: "Topologies des réseaux (1h) — Séance 3/4", contenu: "Bus, étoile, anneau." },
  { id: "M4-RI-S4", module: "Module 4 : Réseaux et Internet", titre: "Avantages et inconvénients (1h) — Séance 4/4", contenu: "Partage et sécurité." },
  { id: "M4-IN-S1", module: "Module 4 : Réseaux et Internet", titre: "Réseau Internet : Définition (1h) — Séance 1/10", contenu: "Architecture client/serveur." },
  { id: "M4-IN-S2", module: "Module 4 : Réseaux et Internet", titre: "Réseau Internet : Connexion (1h) — Séance 2/10", contenu: "Équipements et FAI." },
  { id: "M4-IN-S3", module: "Module 4 : Réseaux et Internet", titre: "Services d'Internet : Le Web (1h) — Séance 3/10", contenu: "Navigateurs et URL." },
  { id: "M4-IN-S4", module: "Module 4 : Réseaux et Internet", titre: "Recherche documentaire (1h) — Séance 4/10", contenu: "Moteurs de recherche." },
  { id: "M4-IN-S5", module: "Module 4 : Réseaux et Internet", titre: "Courrier électronique (1h) — Séance 5/10", contenu: "Gestion des e-mails." },
  { id: "M4-IN-S6", module: "Module 4 : Réseaux et Internet", titre: "Chat pédagogique (1h) — Séance 6/10", contenu: "Communication synchrone." },
  { id: "M4-IN-S7", module: "Module 4 : Réseaux et Internet", titre: "Avantages et inconvénients (1h) — Séance 7/10", contenu: "Analyse critique." },
  { id: "M4-IN-S8", module: "Module 4 : Réseaux et Internet", titre: "Aspect éthique et sécurité (1h) — Séance 8/10", contenu: "Charte et protection." },
  { id: "M4-IN-S9", module: "Module 4 : Réseaux et Internet", titre: "Mini-projet collaboratif (1h) — Séance 9/10", contenu: "Recherche en groupe." },
  { id: "M4-IN-S10", module: "Module 4 : Réseaux et Internet", titre: "Restitution et synthèse (1h) — Séance 10/10", contenu: "Bilan du module." },
  { id: "M4-EV-F1", module: "Module 4 : Réseaux et Internet", titre: "Évaluation formative — Module 4 (1h)", contenu: "Vérification des acquis." },
  { id: "M4-EV-S1", module: "Module 4 : Réseaux et Internet", titre: "Évaluation sommative — Module 4 (1h)", contenu: "Épreuve finale." }
];



function createEmptySemNotes() {
  return { cc1: "", cc2: "", activite: "", cahier: "", cc3: "", cc4: "", tp: "" };
}

class DataStore {
  constructor() {
    this.state = this.load();
  }

  load() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (raw) {
        const parsed = JSON.parse(raw);
        return {
          config: { ...DEFAULT_CONFIG, ...(parsed.config || {}) },
          dictionnaire_seances:
            Array.isArray(parsed.dictionnaire_seances) && parsed.dictionnaire_seances.length
              ? parsed.dictionnaire_seances
              : [...DEFAULT_DICTIONNAIRE_SEANCES],
          students: parsed.students || {},
          cahier_journal: parsed.cahier_journal || [],
          quiz_config: parsed.quiz_config || {}
        };
      }
    } catch (e) {
      console.error("Erreur lors du chargement :", e);
    }

    const initial = {
      config: { ...DEFAULT_CONFIG },
      dictionnaire_seances: [...DEFAULT_DICTIONNAIRE_SEANCES],
      students: {},
      cahier_journal: []
    };
    DEFAULT_CONFIG.classes.forEach((cls) => {
      initial.students[cls] = [];
    });
    return initial;
  }

  save() {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(this.state));
      this._syncToCloud();
    } catch (e) {
      console.error("Erreur lors de la sauvegarde :", e);
    }
  }

  reset() {
    localStorage.removeItem(STORAGE_KEY);
    this.state = this.load();
    this.save();
  }

  getClassStudents(className) {
    if (!this.state.students[className]) {
      this.state.students[className] = [];
    }
    this.state.students[className].forEach((s) => {
      if (!s.notes) s.notes = { S1: createEmptySemNotes(), S2: createEmptySemNotes() };
      ["S1", "S2"].forEach((sem) => {
        s.notes[sem] = { ...createEmptySemNotes(), ...(s.notes[sem] || {}) };
      });
    });
    return this.state.students[className];
  }

  setClassStudents(className, list) {
    this.state.students[className] = list;
    this.save();
  }

  addStudent(className, studentObj) {
    const list = this.getClassStudents(className);
    if (list.some((s) => s.matricule === studentObj.matricule)) {
      throw new Error(`Le Code Massar ${studentObj.matricule} existe déjà dans ${className}.`);
    }
    const num = list.length + 1;
    list.push({
      numero: num,
      matricule: studentObj.matricule,
      nom: studentObj.nom,
      date_naiss: studentObj.date_naiss || "",
      groupe: num % 2 === 1 ? "G1" : "G2",
      poste: `P${Math.floor((num - 1) / 2) + 1}`,
      seat: ((num - 1) % 2) + 1,
      bonus: 0,
      notes: {
        S1: createEmptySemNotes(),
        S2: createEmptySemNotes()
      },
      absences: []
    });
    this.save();
  }

  removeStudent(className, matricule) {
    const list = this.getClassStudents(className).filter((s) => s.matricule !== matricule);
    list.forEach((s, idx) => {
      s.numero = idx + 1;
    });
    this.state.students[className] = list;
    this.save();
  }

  findSeanceByClassAndDate(className, date) {
    return this.state.cahier_journal.find((x) => x.classe === className && x.date === date) || null;
  }

  /**
   * 1 seule séance par date et par classe :
   * Si la séance existe déjà à cette date, renvoie { status: "EXISTS" } sauf si forceModify = true.
   */
  addOrUpdateSeanceUniquePerDate(entry, forceModify = false) {
    const existingIdx = this.state.cahier_journal.findIndex(
      (x) => x.classe === entry.classe && x.date === entry.date
    );

    if (existingIdx !== -1 && !forceModify) {
      return { status: "EXISTS", existing: this.state.cahier_journal[existingIdx] };
    }

    if (existingIdx !== -1 && forceModify) {
      this.state.cahier_journal[existingIdx] = {
        ...this.state.cahier_journal[existingIdx],
        ...entry,
        id: this.state.cahier_journal[existingIdx].id
      };
      this.save();
      return { status: "MODIFIED", entry: this.state.cahier_journal[existingIdx] };
    }

    this.state.cahier_journal.unshift(entry);
    this.save();
    return { status: "ADDED", entry };
  }

  static computeMoyenne(noteObj, bonus = 0) {
    if (!noteObj) return null;
    const parseNum = (v) =>
      v !== "" && v !== null && v !== undefined && !isNaN(parseFloat(v)) ? parseFloat(v) : null;

    const actVal = parseNum(noteObj.activite);
    const tpVal = noteObj.cc3 !== "" && noteObj.cc3 !== undefined ? noteObj.cc3 : noteObj.tp;
    const otherVals = [noteObj.cc1, noteObj.cc2, noteObj.cahier, tpVal, noteObj.cc4]
      .map(parseNum)
      .filter((v) => v !== null);

    if (otherVals.length === 0 && actVal === null) return null;

    let baseAvg;
    if (actVal !== null && otherVals.length > 0) {
      const othersAvg = otherVals.reduce((a, b) => a + b, 0) / otherVals.length;
      baseAvg = othersAvg * 0.75 + actVal * 0.25;
    } else if (actVal !== null && otherVals.length === 0) {
      baseAvg = actVal;
    } else {
      baseAvg = otherVals.reduce((a, b) => a + b, 0) / otherVals.length;
    }

    const finalVal = Math.max(0, Math.min(20, baseAvg + (parseFloat(bonus) || 0)));
    return +finalVal.toFixed(2);
  }

  async syncFromCloud() {
    if (!window.SupabaseDB || typeof window.SupabaseDB.fetchParametres !== "function") {
      return false;
    }
    try {
      const params = await window.SupabaseDB.fetchParametres();
      if (params && params.etat_gestion_notes) {
        const cloudState = JSON.parse(params.etat_gestion_notes);
        if (cloudState && cloudState.config) {
          this.state = {
            config: { ...DEFAULT_CONFIG, ...cloudState.config },
            dictionnaire_seances:
              Array.isArray(cloudState.dictionnaire_seances) && cloudState.dictionnaire_seances.length
                ? cloudState.dictionnaire_seances
                : [...DEFAULT_DICTIONNAIRE_SEANCES],
            students: cloudState.students || {},
            cahier_journal: cloudState.cahier_journal || [],
            massar_meta: cloudState.massar_meta || {},
            quiz_config: cloudState.quiz_config || {}
          };
          localStorage.setItem(STORAGE_KEY, JSON.stringify(this.state));
          return true;
        }
      }
    } catch (err) {
      console.warn("Lecture Supabase impossible, cache local conservé :", err);
    }
    return false;
  }

  async _syncToCloud() {
    if (!window.SupabaseDB || typeof window.SupabaseDB.setParametre !== "function") {
      return;
    }
    try {
      await window.SupabaseDB.setParametre(
        "etat_gestion_notes",
        JSON.stringify(this.state),
        "État complet de l'application Gestion Notes"
      );
    } catch (err) {
      console.warn("Synchronisation Supabase différée :", err);
    }
  }
}


// جلب الأسئلة المعدلة من Supabase لـ module_path محدد
async function chargerQuestionsDepuisSupabase(modulePath) {
  const client = window.supabaseClient || window.supabase;
  if (!client || typeof client.from !== "function" || !modulePath) {
    return null;
  }

  try {
    const { data, error } = await client
      .from("quiz_questions")
      .select("*")
      .eq("module_path", modulePath)
      .eq("is_active", true)
      .order("order_index", { ascending: true });

    if (error) {
      console.warn("تعذر جلب الأسئلة من Supabase:", error);
      return null;
    }

    if (!Array.isArray(data) || data.length === 0) {
      return null;
    }

    return data.map((row) => ({
      id: row.question_id,
      question_id: row.question_id,
      type: row.question_type || "qcm",
      question_type: row.question_type || "qcm",
      question: row.question_text || "",
      question_text: row.question_text || "",
      media_url: row.media_url || null,
      options: Array.isArray(row.options_json) ? row.options_json : [],
      options_json: Array.isArray(row.options_json) ? row.options_json : [],
      interaction_config: row.interaction_config || {},
      correct_answer: row.correct_answer_json || {},
      correct_answer_json: row.correct_answer_json || {},
      explanation: row.explanation || "",
      points: Number(row.points ?? 1)
    }));
  } catch (err) {
    console.warn("خطأ غير متوقع أثناء قراءة Supabase:", err);
    return null;
  }
}


// --- بداية الربط الهجين مع Supabase والنسخة المحلية ---
function getActiveQuizModulePath(explicitPath) {
  if (explicitPath) return explicitPath;
  const activeSelect = document.querySelector("#moduleSelect, #quizModuleSelect, [data-module-path]");
  if (activeSelect) {
    return activeSelect.value || activeSelect.getAttribute("data-module-path") || window.currentModulePath || null;
  }
  return window.currentModulePath || null;
}

async function chargerQuestionsAvecFallback(modulePath, fallbackFn) {
  const targetModule = getActiveQuizModulePath(modulePath);
  const client = window.supabaseClient || window.supabase;

  if (client && typeof client.from === "function" && targetModule) {
    try {
      const { data, error } = await client
        .from("quiz_questions")
        .select("*")
        .eq("module_path", targetModule)
        .eq("is_active", true)
        .order("order_index", { ascending: true });

      if (!error && Array.isArray(data) && data.length > 0) {
        return data.map((row) => ({
          id: row.question_id,
          question_id: row.question_id,
          module_path: row.module_path,
          order_index: Number(row.order_index ?? 0),
          type: row.question_type || "qcm",
          question_type: row.question_type || "qcm",
          question: row.question_text || "",
          question_text: row.question_text || "",
          media_url: row.media_url || null,
          options: Array.isArray(row.options_json) ? row.options_json : [],
          options_json: Array.isArray(row.options_json) ? row.options_json : [],
          interaction_config: row.interaction_config || {},
          correct_answer: row.correct_answer_json || {},
          correct_answer_json: row.correct_answer_json || {},
          explanation: row.explanation || "",
          points: Number(row.points ?? 1),
          source: "supabase"
        }));
      }
    } catch (err) {
      console.warn("تعذر القراءة من Supabase، سيتم الرجوع للملف المحلي:", err);
    }
  }

  if (typeof fallbackFn === "function") {
    return await fallbackFn(targetModule);
  }
  return [];
}

async function enregistrerQuestionSupabaseEtLocal(questionData, exportJsonFile = false) {
  const targetModule = getActiveQuizModulePath(questionData?.module_path);
  const client = window.supabaseClient || window.supabase;

  const normalized = {
    module_path: targetModule || "default",
    module_label: questionData?.module_label || targetModule || "Module",
    question_id: String(questionData?.question_id ?? questionData?.id ?? Date.now()),
    order_index: Number(questionData?.order_index ?? 0),
    question_type: questionData?.question_type || questionData?.type || "qcm",
    question_text: questionData?.question_text || questionData?.question || "",
    media_url: questionData?.media_url || null,
    options_json: questionData?.options_json || questionData?.options || [],
    interaction_config: questionData?.interaction_config || {},
    correct_answer_json: questionData?.correct_answer_json || questionData?.correct_answer || {},
    explanation: questionData?.explanation || null,
    points: Number(questionData?.points ?? 1),
    is_active: questionData?.is_active !== false,
    updated_at: new Date().toISOString()
  };

  let savedToSupabase = false;
  if (client && typeof client.from === "function") {
    const { error } = await client
      .from("quiz_questions")
      .upsert([normalized], { onConflict: "module_path,question_id" });

    if (!error) {
      savedToSupabase = true;
    } else {
      console.error("خطأ أثناء الحفظ في Supabase:", error);
    }
  }

  try {
    const storageKey = "local_quiz_questions_" + normalized.module_path;
    const currentList = JSON.parse(localStorage.getItem(storageKey) || "[]");
    const idx = currentList.findIndex(
      (item) => String(item.question_id ?? item.id) === normalized.question_id
    );
    if (idx >= 0) {
      currentList[idx] = normalized;
    } else {
      currentList.push(normalized);
    }
    localStorage.setItem(storageKey, JSON.stringify(currentList, null, 2));

    if (exportJsonFile) {
      const blob = new Blob([JSON.stringify(currentList, null, 2)], { type: "application/json" });
      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.download = `${normalized.module_path.replace(/[^a-zA-Z0-9_-]/g, "_")}_questions.json`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      URL.revokeObjectURL(url);
    }
  } catch (err) {
    console.warn("تعذر تحديث النسخة المحلية:", err);
  }

  return savedToSupabase;
}
// --- نهاية الربط الهجين مع Supabase والنسخة المحلية ---
