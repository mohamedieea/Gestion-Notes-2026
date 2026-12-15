import re
import shutil
from pathlib import Path

# ==============================================================================
# 1. Chemins du projet
# ==============================================================================
PROJECT_DIR = Path(r"C:\Users\mohamed\Documents\GitHub\Gestion-Notes-2026")
INDEX_HTML = PROJECT_DIR / "index.html"
APP_JS = PROJECT_DIR / "js" / "app.js"
WWW_DIR = PROJECT_DIR / "www"

# ==============================================================================
# 2. Panneau d'édition complet (Type de question, Question, Réponses, Note)
# ==============================================================================
EDITOR_MODAL_HTML = """
<!-- Éditeur complet de questions quiz (QCM, Cliquer-Glisser, Tableau/Appariement) -->
<div id="quizFullEditorModal" style="display:none;position:fixed;inset:0;background:rgba(0,0,0,0.55);z-index:9999;align-items:center;justify-content:center;padding:16px;">
  <div style="background:#fff;color:#111;max-width:760px;width:100%;max-height:90vh;overflow:auto;border-radius:8px;padding:20px;box-shadow:0 10px 30px rgba(0,0,0,0.3);font-family:sans-serif;">
    <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid #ddd;padding-bottom:10px;margin-bottom:14px;">
      <h3 style="margin:0;font-size:18px;">Éditeur Quiz — <span id="qfeActiveFileLabel"></span></h3>
      <button type="button" id="qfeCloseBtn" style="padding:4px 10px;cursor:pointer;">Fermer</button>
    </div>

    <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:12px;">
      <div>
        <label style="display:block;font-weight:bold;margin-bottom:4px;">Question à modifier</label>
        <select id="qfeQuestionSelect" style="width:100%;padding:6px;"></select>
      </div>
      <div>
        <label style="display:block;font-weight:bold;margin-bottom:4px;">Style / Type de question</label>
        <select id="qfeTypeSelect" style="width:100%;padding:6px;">
          <option value="qcm">Choix multiples (QCM)</option>
          <option value="dragdrop">Cliquer-Glisser (Drag &amp; Drop)</option>
          <option value="matching">Tableau / Correspondance</option>
        </select>
      </div>
    </div>

    <div style="margin-bottom:12px;">
      <label style="display:block;font-weight:bold;margin-bottom:4px;">Énoncé de la question</label>
      <textarea id="qfePromptInput" rows="2" style="width:100%;padding:6px;"></textarea>
    </div>

    <div id="qfeStyleOptionsBox" style="background:#f7f9fc;border:1px solid #d9e2ec;border-radius:6px;padding:12px;margin-bottom:12px;"></div>

    <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:16px;">
      <div>
        <label style="display:block;font-weight:bold;margin-bottom:4px;">Points (bonne réponse)</label>
        <input type="number" id="qfePointsInput" step="0.5" value="1" style="width:100%;padding:6px;" />
      </div>
      <div>
        <label style="display:block;font-weight:bold;margin-bottom:4px;">Pénalité / Note négative</label>
        <input type="number" id="qfePenaltyInput" step="0.5" value="0" style="width:100%;padding:6px;" />
      </div>
    </div>

    <div style="display:flex;justify-content:flex-end;gap:10px;">
      <button type="button" id="qfeApplyBtn" style="padding:8px 16px;background:#0489B1;color:#fff;border:none;border-radius:4px;cursor:pointer;font-weight:bold;">Appliquer et exporter JSON</button>
    </div>
  </div>
</div>
"""

FULL_EDITOR_JS = """
// --- Éditeur modulaire QCM / Cliquer-Glisser / Tableau + garde renderQuizAdminForm ---
(function initFullQuizEditor() {
  const DEFAULT_QUESTIONS = [
    {
      id: 1,
      type: "qcm",
      question: "Quel est le rôle principal d'un système d'exploitation ?",
      points: 1,
      penalty: 0,
      choices: ["Gérer les ressources matérielles et logicielles", "Créer des tableaux", "Saisir du texte"],
      correctIndex: 0,
      dragItems: ["Mémoire RAM", "Disque dur", "Processeur"],
      dragTargets: ["Stockage volatil", "Stockage permanent", "Calcul"],
      tableRows: ["Ligne 1", "Ligne 2"],
      tableCols: ["Critère A", "Critère B"]
    }
  ];

  let currentQuestions = DEFAULT_QUESTIONS.map((q) => ({ ...q }));

  function renderStyleFields(type, q) {
    const box = document.getElementById("qfeStyleOptionsBox");
    if (!box) return;

    if (type === "qcm") {
      const choicesText = (q.choices || ["Choix 1", "Choix 2", "Choix 3"]).join("\\n");
      const corrIdx = Number.isInteger(q.correctIndex) ? q.correctIndex : 0;
      box.innerHTML = `
        <div style="font-weight:bold;margin-bottom:6px;">Paramètres QCM (une réponse par ligne)</div>
        <textarea id="qfeChoicesInput" rows="4" style="width:100%;padding:6px;margin-bottom:8px;">${choicesText}</textarea>
        <label style="display:block;font-weight:bold;margin-bottom:4px;">Index de la bonne réponse (0 = 1ère ligne)</label>
        <input type="number" id="qfeCorrectIndexInput" min="0" value="${corrIdx}" style="width:120px;padding:6px;" />
      `;
    } else if (type === "dragdrop") {
      const itemsText = (q.dragItems || ["Élément A", "Élément B"]).join("\\n");
      const targetsText = (q.dragTargets || ["Zone Cible A", "Zone Cible B"]).join("\\n");
      box.innerHTML = `
        <div style="font-weight:bold;margin-bottom:6px;">Paramètres Cliquer-Glisser (style Module 1)</div>
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;">
          <div>
            <label style="display:block;font-size:13px;margin-bottom:4px;">Étiquettes à glisser (1 par ligne)</label>
            <textarea id="qfeDragItemsInput" rows="4" style="width:100%;padding:6px;">${itemsText}</textarea>
          </div>
          <div>
            <label style="display:block;font-size:13px;margin-bottom:4px;">Zones cibles (1 par ligne)</label>
            <textarea id="qfeDragTargetsInput" rows="4" style="width:100%;padding:6px;">${targetsText}</textarea>
          </div>
        </div>
      `;
    } else {
      const rowsText = (q.tableRows || ["Élément 1", "Élément 2"]).join("\\n");
      const colsText = (q.tableCols || ["Colonne 1", "Colonne 2"]).join("\\n");
      box.innerHTML = `
        <div style="font-weight:bold;margin-bottom:6px;">Paramètres Tableau / Correspondance</div>
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;">
          <div>
            <label style="display:block;font-size:13px;margin-bottom:4px;">Lignes / éléments (1 par ligne)</label>
            <textarea id="qfeTableRowsInput" rows="4" style="width:100%;padding:6px;">${rowsText}</textarea>
          </div>
          <div>
            <label style="display:block;font-size:13px;margin-bottom:4px;">Colonnes / catégories (1 par ligne)</label>
            <textarea id="qfeTableColsInput" rows="4" style="width:100%;padding:6px;">${colsText}</textarea>
          </div>
        </div>
      `;
    }
  }

  function loadQuestionIntoForm(index) {
    const q = currentQuestions[index] || currentQuestions[0];
    if (!q) return;
    document.getElementById("qfeTypeSelect").value = q.type || "qcm";
    document.getElementById("qfePromptInput").value = q.question || "";
    document.getElementById("qfePointsInput").value = q.points ?? 1;
    document.getElementById("qfePenaltyInput").value = q.penalty ?? 0;
    renderStyleFields(q.type || "qcm", q);
  }

  function populateQuestionList() {
    const sel = document.getElementById("qfeQuestionSelect");
    if (!sel) return;
    sel.innerHTML = "";
    currentQuestions.forEach((q, idx) => {
      const opt = document.createElement("option");
      opt.value = String(idx);
      opt.textContent = `Q${idx + 1} [${(q.type || "qcm").toUpperCase()}] : ${(q.question || "").slice(0, 45)}`;
      sel.appendChild(opt);
    });
    sel.value = "0";
    loadQuestionIntoForm(0);
  }

  function openFullQuizEditor(moduleName, filePath) {
    const modal = document.getElementById("quizFullEditorModal");
    if (!modal) {
      alert("Éditeur (" + moduleName + ") : " + filePath);
      return;
    }
    const label = document.getElementById("qfeActiveFileLabel");
    if (label) label.textContent = `${moduleName} — ${filePath}`;
    populateQuestionList();
    modal.style.display = "flex";
  }

  window.openFullQuizEditor = openFullQuizEditor;

  function patchControllerPrototype() {
    if (typeof AppController !== "undefined" && AppController.prototype) {
      if (typeof AppController.prototype.renderQuizAdminForm !== "function") {
        AppController.prototype.renderQuizAdminForm = function () {
          const el = document.getElementById("quizAdminFormContainer");
          if (el && !el.dataset.ready) {
            el.dataset.ready = "1";
          }
        };
      }
      AppController.prototype.openQuizEditor = function (moduleName, filePath) {
        openFullQuizEditor(moduleName, filePath);
      };
    }
    if (window.appController && typeof window.appController.renderQuizAdminForm !== "function") {
      window.appController.renderQuizAdminForm = function () {};
    }
  }

  document.addEventListener("DOMContentLoaded", () => {
    patchControllerPrototype();

    const selQ = document.getElementById("qfeQuestionSelect");
    const selType = document.getElementById("qfeTypeSelect");
    const btnClose = document.getElementById("qfeCloseBtn");
    const btnApply = document.getElementById("qfeApplyBtn");
    const btnMod1 = document.getElementById("btnModifierModule1");

    if (selQ) {
      selQ.addEventListener("change", () => loadQuestionIntoForm(Number(selQ.value) || 0));
    }
    if (selType) {
      selType.addEventListener("change", () => {
        const idx = Number(selQ ? selQ.value : 0) || 0;
        const q = currentQuestions[idx] || currentQuestions[0];
        q.type = selType.value;
        renderStyleFields(q.type, q);
      });
    }
    if (btnClose) {
      btnClose.addEventListener("click", () => {
        document.getElementById("quizFullEditorModal").style.display = "none";
      });
    }
    if (btnApply) {
      btnApply.addEventListener("click", () => {
        const idx = Number(selQ ? selQ.value : 0) || 0;
        const q = currentQuestions[idx] || currentQuestions[0];
        q.type = document.getElementById("qfeTypeSelect").value;
        q.question = document.getElementById("qfePromptInput").value;
        q.points = Number(document.getElementById("qfePointsInput").value) || 0;
        q.penalty = Number(document.getElementById("qfePenaltyInput").value) || 0;

        if (q.type === "qcm") {
          const lines = (document.getElementById("qfeChoicesInput")?.value || "").split("\\n").map((s) => s.trim()).filter(Boolean);
          q.choices = lines.length ? lines : ["Choix 1", "Choix 2"];
          q.correctIndex = Number(document.getElementById("qfeCorrectIndexInput")?.value) || 0;
        } else if (q.type === "dragdrop") {
          q.dragItems = (document.getElementById("qfeDragItemsInput")?.value || "").split("\\n").map((s) => s.trim()).filter(Boolean);
          q.dragTargets = (document.getElementById("qfeDragTargetsInput")?.value || "").split("\\n").map((s) => s.trim()).filter(Boolean);
        } else {
          q.tableRows = (document.getElementById("qfeTableRowsInput")?.value || "").split("\\n").map((s) => s.trim()).filter(Boolean);
          q.tableCols = (document.getElementById("qfeTableColsInput")?.value || "").split("\\n").map((s) => s.trim()).filter(Boolean);
        }

        window.exportedQuizPatch = JSON.parse(JSON.stringify(currentQuestions));
        populateQuestionList();
        alert("Question mise à jour en mémoire (window.exportedQuizPatch prêt pour export/injection).");
      });
    }
    if (btnMod1) {
      btnMod1.addEventListener("click", (e) => {
        e.stopImmediatePropagation();
        const select = document.getElementById("m1QuizFileSelect");
        const chosen = (select && select.value) || window.activeQuizFile || "www/Module1/page.js";
        openFullQuizEditor("Module 1", chosen);
      }, true);
    }
  });
})();
"""


def backup_file(path: Path) -> None:
    bak = path.with_suffix(path.suffix + ".bak")
    if not bak.exists():
        shutil.copy2(path, bak)


def run_patch() -> None:
    if INDEX_HTML.exists():
        backup_file(INDEX_HTML)
        html_txt = INDEX_HTML.read_text(encoding="utf-8", errors="replace")
        if "quizFullEditorModal" not in html_txt:
            if "</body>" in html_txt:
                html_txt = html_txt.replace("</body>", EDITOR_MODAL_HTML + "\n</body>", 1)
            else:
                html_txt += "\n" + EDITOR_MODAL_HTML
            INDEX_HTML.write_text(html_txt, encoding="utf-8")
            print(f"[OK] Modale ajoutée dans {INDEX_HTML}")
        else:
            print("[INFO] Modale déjà présente dans index.html")
    else:
        print(f"[ERREUR] {INDEX_HTML} introuvable")

    if APP_JS.exists():
        backup_file(APP_JS)
        js_txt = APP_JS.read_text(encoding="utf-8", errors="replace")
        if "initFullQuizEditor" not in js_txt:
            js_txt += "\n" + FULL_EDITOR_JS
            APP_JS.write_text(js_txt, encoding="utf-8")
            print(f"[OK] Éditeur complet et garde renderQuizAdminForm ajoutés dans {APP_JS}")
        else:
            print("[INFO] Éditeur complet déjà présent dans app.js")
    else:
        print(f"[ERREUR] {APP_JS} introuvable")


if __name__ == "__main__":
    run_patch()