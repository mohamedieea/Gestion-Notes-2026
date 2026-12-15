from pathlib import Path
import shutil

# Chemin vers ton fichier JS cible (adapte selon ton dossier)
JS_FILE_PATH = Path("js/supabase_questions.js")

JS_CODE = """import { createClient } from 'https://esm.sh/@supabase/supabase-js@2';

// Remplace par tes propres identifiants Supabase
const SUPABASE_URL = 'https://TON_PROJET.supabase.co';
const SUPABASE_ANON_KEY = 'TA_CLE_ANON_PUBLIQUE';

const supabase = createClient(SUPABASE_URL, SUPABASE_ANON_KEY);

/**
 * Récupère les questions d'un module et d'une page donnée
 */
async function fetchQuestions(moduleId, pageNumber) {
  const { data, error } = await supabase
    .from('questions')
    .select('id, module, page, question_text, options_json, correct_answer_json')
    .eq('module', moduleId)
    .eq('page', pageNumber)
    .order('id', { ascending: true });

  if (error) {
    console.error('Erreur Supabase :', error.message);
    return [];
  }

  return data ?? [];
}

/**
 * Affiche les questions dans un conteneur HTML (#quiz-container)
 */
async function renderQuestions(moduleId, pageNumber, containerId = 'quiz-container') {
  const container = document.getElementById(containerId);
  if (!container) {
    console.error(`Élément #${containerId} introuvable dans le DOM.`);
    return;
  }

  container.innerHTML = '<p>Chargement des questions...</p>';

  const questions = await fetchQuestions(moduleId, pageNumber);

  if (questions.length === 0) {
    container.innerHTML = `<p>Aucune question trouvée pour le module ${moduleId}, page ${pageNumber}.</p>`;
    return;
  }

  container.innerHTML = '';

  questions.forEach((q, index) => {
    const options =
      typeof q.options_json === 'string' ? JSON.parse(q.options_json) : q.options_json;
    const correctAnswer =
      typeof q.correct_answer_json === 'string'
        ? JSON.parse(q.correct_answer_json)
        : q.correct_answer_json;

    const card = document.createElement('div');
    card.className = 'question-card';

    const title = document.createElement('h3');
    title.textContent = `${index + 1}. ${q.question_text}`;
    card.appendChild(title);

    const list = document.createElement('ul');
    const optionItems = Array.isArray(options) ? options : Object.values(options || {});

    optionItems.forEach((opt) => {
      const li = document.createElement('li');
      li.textContent = typeof opt === 'object' ? JSON.stringify(opt) : String(opt);
      list.appendChild(li);
    });

    card.appendChild(list);
    card.dataset.correctAnswer = JSON.stringify(correctAnswer);
    container.appendChild(card);
  });
}

// Exemple d'appel : Module 1, Page 10
renderQuestions(1, 10);
"""


def apply_js_file(target_path: Path, content: str) -> None:
    target_path.parent.mkdir(parents=True, exist_ok=True)

    if target_path.exists():
        backup_path = target_path.with_suffix(target_path.suffix + ".bak")
        shutil.copy2(target_path, backup_path)
        print(f"Sauvegarde créée : {backup_path}")

    target_path.write_text(content.lstrip(), encoding="utf-8")
    print(f"Fichier JS mis à jour avec succès : {target_path}")


if __name__ == "__main__":
    apply_js_file(JS_FILE_PATH, JS_CODE)