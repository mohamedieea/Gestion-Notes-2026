let currentQuestions = [];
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
