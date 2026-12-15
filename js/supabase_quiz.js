import { createClient } from 'https://esm.sh/@supabase/supabase-js@2';

const SUPABASE_URL = "https://jvmvzmexysifivrlmqfm.supabase.co";
const SUPABASE_PUBLISHABLE_KEY = "sb_publishable_dSf-6hXaFtJXB6eOC6EUsQ_uHxbYnB6";
const TABLE_NAME = "quiz_questions";

const supabase = createClient(SUPABASE_URL, SUPABASE_PUBLISHABLE_KEY);

let currentLoadedQuestions = [];
let editingQuestionId = null;

function parseJsonSafe(val, fallback) {
  if (val === null || val === undefined) return fallback;
  if (typeof val === "object") return val;
  try {
    return JSON.parse(val);
  } catch {
    return fallback;
  }
}

// 1. CHARGER : récupère les questions depuis Supabase (Module + Page)
export async function chargerQuestions(moduleVal, pageVal, containerId = "quiz-container") {
  const container = document.getElementById(containerId);
  if (container) container.innerHTML = "<p>Chargement depuis Supabase...</p>";

  let query = supabase
    .from(TABLE_NAME)
    .select("*")
    .order("question_id", { ascending: true });

  if (moduleVal !== undefined && moduleVal !== null && moduleVal !== "") {
    query = query.eq("module", isNaN(Number(moduleVal)) ? moduleVal : Number(moduleVal));
  }
  if (pageVal !== undefined && pageVal !== null && pageVal !== "") {
    query = query.eq("page", isNaN(Number(pageVal)) ? pageVal : Number(pageVal));
  }

  const { data, error } = await query;

  if (error) {
    console.error("Erreur chargerQuestions:", error.message);
    if (container) container.innerHTML = `<p style="color:red;">Erreur : ${error.message}</p>`;
    return [];
  }

  currentLoadedQuestions = data || [];
  renderList(currentLoadedQuestions, containerId);
  return currentLoadedQuestions;
}

// 2. AFFICHAGE (Élève & Professeur)
export function renderList(questions, containerId = "quiz-container") {
  const container = document.getElementById(containerId);
  if (!container) {
    console.warn("Conteneur introuvable:", containerId);
    return;
  }

  if (!questions || questions.length === 0) {
    container.innerHTML = "<p>Aucune question trouvée dans Supabase.</p>";
    return;
  }

  container.innerHTML = "";

  questions.forEach((q, idx) => {
    const qId = q.id ?? q.question_id ?? idx;
    const qText = q.question_text ?? q.question ?? "";
    const options = parseJsonSafe(q.options_json, []);
    const correctAns = parseJsonSafe(q.correct_answer_json, null);

    const card = document.createElement("div");
    card.className = "quiz-question-card";
    card.dataset.qid = qId;

    const heading = document.createElement("h4");
    heading.textContent = `${idx + 1}. ${qText}`;
    card.appendChild(heading);

    const ul = document.createElement("ul");
    const optList = Array.isArray(options) ? options : Object.values(options || {});
    optList.forEach((opt) => {
      const li = document.createElement("li");
      li.textContent = typeof opt === "object" ? JSON.stringify(opt) : String(opt);
      ul.appendChild(li);
    });
    card.appendChild(ul);

    const editBtn = document.createElement("button");
    editBtn.type = "button";
    editBtn.textContent = "Modifier";
    editBtn.addEventListener("click", () => preparerModification(qId));
    card.appendChild(editBtn);

    if (correctAns !== null) {
      const badge = document.createElement("small");
      badge.style.display = "block";
      badge.style.marginTop = "6px";
      badge.textContent = `Bonne réponse : ${JSON.stringify(correctAns)}`;
      card.appendChild(badge);
    }

    container.appendChild(card);
  });
}

// 3. PREPARER MODIFIER : remplit les champs du formulaire depuis la question chargée
export function preparerModification(qId) {
  const found = currentLoadedQuestions.find(
    (item) => String(item.id ?? item.question_id) === String(qId)
  );
  if (!found) {
    console.warn("Question introuvable pour modification:", qId);
    return;
  }

  editingQuestionId = found.id ?? found.question_id;

  const textInput =
    document.getElementById("question-text-input") ||
    document.querySelector('[name="question_text"]');
  const optsInput =
    document.getElementById("options-json-input") ||
    document.querySelector('[name="options_json"]');
  const ansInput =
    document.getElementById("correct-answer-input") ||
    document.querySelector('[name="correct_answer_json"]');

  if (textInput) textInput.value = found.question_text ?? "";
  if (optsInput) {
    optsInput.value =
      typeof found.options_json === "string"
        ? found.options_json
        : JSON.stringify(found.options_json ?? [], null, 2);
  }
  if (ansInput) {
    ansInput.value =
      typeof found.correct_answer_json === "string"
        ? found.correct_answer_json
        : JSON.stringify(found.correct_answer_json ?? "");
  }
}

// 4. ENREGISTRER LA MODIFICATION dans Supabase
export async function sauvegarderModification(updatedFields = {}) {
  if (editingQuestionId === null) {
    console.warn("Aucune question sélectionnée pour modification.");
    return null;
  }

  const pkColumn = currentLoadedQuestions.some((x) => "id" in x) ? "id" : "question_id";

  const { data, error } = await supabase
    .from(TABLE_NAME)
    .update(updatedFields)
    .eq(pkColumn, editingQuestionId)
    .select();

  if (error) {
    console.error("Erreur sauvegarde Supabase:", error.message);
    alert("Erreur lors de la modification : " + error.message);
    return null;
  }

  editingQuestionId = null;
  const modVal = document.getElementById("module-select")?.value ?? 1;
  const pageVal = document.getElementById("page-select")?.value ?? 6;
  await chargerQuestions(modVal, pageVal);
  return data;
}

// Connexion automatique des boutons Charger / Modifier s'ils existent dans le DOM
document.addEventListener("DOMContentLoaded", () => {
  const loadBtn =
    document.getElementById("btn-charger") ||
    Array.from(document.querySelectorAll("button")).find((b) =>
      /charger/i.test(b.textContent || "")
    );

  if (loadBtn) {
    loadBtn.addEventListener("click", () => {
      const modVal = document.getElementById("module-select")?.value ?? 1;
      const pageVal = document.getElementById("page-select")?.value ?? 6;
      chargerQuestions(modVal, pageVal);
    });
  }

  const saveBtn =
    document.getElementById("btn-enregistrer-modif") ||
    document.getElementById("btn-modifier") ||
    Array.from(document.querySelectorAll("button")).find((b) =>
      /enregistrer|valider|sauvegarder/i.test(b.textContent || "")
    );

  if (saveBtn) {
    saveBtn.addEventListener("click", async () => {
      const textVal =
        document.getElementById("question-text-input")?.value ??
        document.querySelector('[name="question_text"]')?.value;
      const optsRaw =
        document.getElementById("options-json-input")?.value ??
        document.querySelector('[name="options_json"]')?.value;
      const ansRaw =
        document.getElementById("correct-answer-input")?.value ??
        document.querySelector('[name="correct_answer_json"]')?.value;

      const payload = {};
      if (textVal !== undefined) payload.question_text = textVal;
      if (optsRaw !== undefined) payload.options_json = parseJsonSafe(optsRaw, optsRaw);
      if (ansRaw !== undefined) payload.correct_answer_json = parseJsonSafe(ansRaw, ansRaw);

      await sauvegarderModification(payload);
    });
  }

  window.SupabaseQuiz = {
    chargerQuestions,
    renderList,
    preparerModification,
    sauvegarderModification,
  };
});
