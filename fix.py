import os

PROJECT_DIR = r"C:\Users\mohamed\Documents\GitHub\Gestion-Notes-2026"
TARGET_JS_FILES = [
    os.path.join(PROJECT_DIR, "js", "app.js"),
    os.path.join(PROJECT_DIR, "app.js"),
]

STUDENT_SUPABASE_JS = """
// --- Chargement des questions Élève depuis Supabase (quiz_questions) ---
const STUDENT_SB_URL = "https://jvmvzmexysifivrlmqfm.supabase.co";
const STUDENT_SB_KEY = "sb_publishable_dSf-6hXaFtJXB6eOC6EUsQ_uHxbYnB6";
const studentSbClient =
    window.sbClient ||
    (window.supabase && window.supabase.createClient
        ? window.supabase.createClient(STUDENT_SB_URL, STUDENT_SB_KEY)
        : null);

const STUDENT_MODULE_MAP = {
  "Module 1": "Module1",
  "Module1": "Module1",
  "Module 2 - Excel": "Module2/Excel",
  "Module2/Excel": "Module2/Excel",
  "Module 2 - Word": "Module2/Word",
  "Module2/Word": "Module2/Word",
  "Module 2 - Systeme Ex": "Module2/systeme_ex",
  "Module2/systeme_ex": "Module2/systeme_ex"
};

function resolveStudentModulePath(rawModule) {
  const clean = (rawModule || "Module1").trim();
  return STUDENT_MODULE_MAP[clean] || clean;
}

async function fetchStudentQuizFromSupabase(rawModule) {
  if (!studentSbClient) {
    throw new Error("Client Supabase non initialisé sur la page.");
  }
  const modulePath = resolveStudentModulePath(rawModule);
  const { data, error } = await studentSbClient
    .from("quiz_questions")
    .select(
      "id, module_path, module_label, question_id, order_index, question_type, question_text, options_json, correct_answer_json"
    )
    .eq("module_path", modulePath)
    .eq("is_active", true)
    .order("order_index", { ascending: true });

  if (error) {
    throw new Error(error.message);
  }
  return { modulePath, questions: data || [] };
}

function renderStudentQuestionsInContainer(questions, modulePath) {
  const container =
    document.getElementById("studentQuizContainer") ||
    document.getElementById("aperçuEleveContainer") ||
    document.getElementById("apercuEleveContainer") ||
    document.getElementById("quizPreviewArea");

  if (!container) return;
  container.innerHTML = "";

  if (!questions.length) {
    container.innerHTML = `<p>Aucune question disponible dans Supabase pour <strong>${modulePath}</strong>.</p>`;
    return;
  }

  questions.forEach((q, idx) => {
    const card = document.createElement("div");
    card.className = "student-question-card";
    card.style.marginBottom = "14px";
    card.style.padding = "12px";
    card.style.border = "1px solid #cbd5e1";
    card.style.borderRadius = "8px";

    const num = q.order_index || idx + 1;
    const title = document.createElement("p");
    title.innerHTML = `<strong>${num}. ${q.question_text}</strong>`;
    card.appendChild(title);

    const options = Array.isArray(q.options_json) ? q.options_json : [];
    const correctList =
      q.correct_answer_json && Array.isArray(q.correct_answer_json.correct)
        ? q.correct_answer_json.correct
        : [];

    if (options.length > 0) {
      options.forEach((optText, optIdx) => {
        const label = document.createElement("label");
        label.style.display = "block";
        label.style.margin = "4px 0";

        const input = document.createElement("input");
        input.type = "radio";
        input.name = `student_q_${q.id || num}`;
        input.value = optText;
        input.dataset.correct = correctList.includes(optText) ? "1" : "0";
        input.id = `q_${num}_opt_${optIdx}`;

        label.appendChild(input);
        label.appendChild(document.createTextNode(" " + optText));
        card.appendChild(label);
      });
    } else {
      const input = document.createElement("input");
      input.type = "text";
      input.placeholder = "Votre réponse...";
      input.dataset.expected = correctList[0] || "";
      card.appendChild(input);
    }

    container.appendChild(card);
  });
}

async function openStudentPreviewFromSupabase() {
  const linkInput = document.getElementById("quizLinkInput") || document.querySelector('input[value*="www/"]');
  const quizSelect = document.getElementById("quizSelect") || document.getElementById("quizModuleSelect");

  let rawModule = quizSelect ? quizSelect.value : "Module1";
  if (linkInput && linkInput.value) {
    const match = linkInput.value.match(/www\\/([^/]+(?:\\/[^/]+)?)/i);
    if (match && match[1]) {
      rawModule = match[1];
    }
  }

  try {
    const { modulePath, questions } = await fetchStudentQuizFromSupabase(rawModule);
    window.currentStudentQuestions = questions;
    renderStudentQuestionsInContainer(questions, modulePath);
  } catch (err) {
    alert(`Erreur chargement Élève Supabase : ${err.message}`);
  }
}

document.addEventListener("DOMContentLoaded", () => {
  const previewBtn =
    document.getElementById("previewStudentBtn") ||
    document.getElementById("btnApercuEleve") ||
    Array.from(document.querySelectorAll("button")).find((b) =>
      b.textContent.includes("Aperçu page Élève")
    );

  if (previewBtn) {
    previewBtn.addEventListener("click", openStudentPreviewFromSupabase);
  }
});
"""


def find_existing_js_file() -> str | None:
  for candidate in TARGET_JS_FILES:
    if os.path.isfile(candidate):
      return candidate
  www_dir = os.path.join(PROJECT_DIR, "www")
  if os.path.isdir(www_dir):
    for root_dir, _, files in os.walk(www_dir):
      for fname in sorted(files):
        if fname.endswith(".js") and not fname.startswith("ludi"):
          return os.path.join(root_dir, fname)
  return None


def patch_student_js() -> None:
  target_file = find_existing_js_file()
  if not target_file:
    fallback_dir = os.path.join(PROJECT_DIR, "js")
    os.makedirs(fallback_dir, exist_ok=True)
    target_file = os.path.join(fallback_dir, "student_supabase.js")

  marker = "fetchStudentQuizFromSupabase"
  existing_content = ""
  if os.path.isfile(target_file):
    with open(target_file, "r", encoding="utf-8", errors="replace") as f:
      existing_content = f.read()

  if marker in existing_content:
    print(f"Déjà présent dans : {target_file}")
    return

  with open(target_file, "w", encoding="utf-8") as f:
    f.write(existing_content + "\n" + STUDENT_SUPABASE_JS)

  print(f"Mis à jour avec succès : {target_file}")


if __name__ == "__main__":
  patch_student_js()