let currentQuestions = [];
let userAnswers = {};
let totalScore = 0;

async function initModule2Quiz() {
  const pathParts = window.location.pathname.split('/').filter(Boolean);
  const moduleFolder = decodeURIComponent(pathParts[pathParts.length - 2] || 'systeme_ex');
  const storageKey = `quiz_override_${moduleFolder}`;

  try {
    const response = await fetch('data/quiz.json?t=' + Date.now());
    const data = await response.json();
    let questions = data.questions || [];

    // Appliquer les modifications de l'enseignant si enregistrées
    const savedOverride = localStorage.getItem(storageKey);
    if (savedOverride) {
      questions = JSON.parse(savedOverride);
    }

    currentQuestions = questions;
    renderQuizQuestions(currentQuestions);
  } catch (err) {
    console.error("Erreur chargement quiz.json :", err);
  }
}

function renderQuizQuestions(questions) {
  // Recherche automatique du conteneur principal du quiz dans ton HTML
  const container =
    document.getElementById('quiz-container') ||
    document.getElementById('questions-container') ||
    document.querySelector('.quiz-body') ||
    document.querySelector('main');

  if (!container) return;

  container.innerHTML = '';

  questions.forEach((q, idx) => {
    const block = document.createElement('div');
    block.className = 'question-block card mb-3 p-3';

    const optionsHtml = q.options
      .map(
        (opt, i) => `
        <label class="option-label" style="display:block; margin:6px 0; cursor:pointer;">
          <input type="radio" name="question_${q.id}" value="${i}"
                 onchange="selectAnswer(${q.id}, ${i})">
          <span>${opt}</span>
        </label>`
      )
      .join('');

    block.innerHTML = `
      <div class="q-header" style="display:flex; justify-content:space-between; font-weight:bold;">
        <span>Question ${idx + 1} / ${questions.length}</span>
        <span>${q.points} pt(s)</span>
      </div>
      <p class="q-title" style="margin:10px 0;">${q.question}</p>
      <div class="q-options">${optionsHtml}</div>
    `;
    container.appendChild(block);
  });

  // Bouton de validation
  const btnDiv = document.createElement('div');
  btnDiv.style.marginTop = '20px';
  btnDiv.innerHTML = `
    <button type="button" onclick="validerQuizModule2()" class="btn-valider">
      Valider mes réponses
    </button>
    <div id="quiz-resultat" style="margin-top:15px; font-weight:bold; font-size:1.2em;"></div>
  `;
  container.appendChild(btnDiv);
}

function selectAnswer(questionId, optionIndex) {
  userAnswers[questionId] = optionIndex;
}

function validerQuizModule2() {
  let note = 0;
  let baremeTotal = 0;

  currentQuestions.forEach((q) => {
    const pts = Number(q.points) || 1;
    baremeTotal += pts;
    if (userAnswers[q.id] === Number(q.reponse)) {
      note += pts;
    }
  });

  const resDiv = document.getElementById('quiz-resultat');
  if (resDiv) {
    resDiv.innerHTML = `Votre note : ${note} / ${baremeTotal}`;
  }
}

document.addEventListener('DOMContentLoaded', initModule2Quiz);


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
