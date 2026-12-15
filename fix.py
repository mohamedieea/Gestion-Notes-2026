import os

RENDER_JS = """let currentQuestions = [];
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
"""

def maj_loader(base_dir="www/Module 2"):
    js_path = os.path.join(base_dir, "js", "quiz-loader.js")
    os.makedirs(os.path.dirname(js_path), exist_ok=True)
    with open(js_path, "w", encoding="utf-8") as f:
        f.write(RENDER_JS)
    print(f"[OK] Moteur d'affichage mis à jour dans : {js_path}")

if __name__ == "__main__":
    maj_loader()