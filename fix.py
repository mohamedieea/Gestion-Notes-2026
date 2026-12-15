import re
import shutil
from pathlib import Path

PROJECT_DIR = Path(r"C:\Users\mohamed\Documents\GitHub\Gestion-Notes-2026")


def trouver_app_js(base_dir: Path) -> Path | None:
    candidats = [
        base_dir / "js" / "app.js",
        base_dir / "app.js",
        base_dir / "www" / "js" / "app.js",
    ]
    for c in candidats:
        if c.exists():
            return c
    for p in base_dir.rglob("app.js"):
        if ".bak" not in p.name:
            return p
    return None


def construire_bloc_quiz_admin() -> str:
    return """

/* ==================== SÉLECTEUR & ÉDITEUR QUIZ (TAB AUTO-ÉVALUATION UNIQUEMENT) ==================== */
(function initQuizSelectorInTabOnly() {
  const QUIZ_MODULES = [
    { label: "Module 1", path: "www/Module1/index.html", folder: "www/Module1" },
    { label: "Système d'exploitation", path: "www/Module2/systeme_ex/index.html", folder: "www/Module2/systeme_ex" },
    { label: "Traitement de texte", path: "www/Module2/Word/index.html", folder: "www/Module2/Word" },
    { label: "Tableur", path: "www/Module2/Excel/index.html", folder: "www/Module2/Excel" }
  ];

  const QUESTION_TYPES = [
    { value: "choix_multiple", label: "Choix multiple" },
    { value: "cliquer_glisser", label: "Cliquer-glisser" },
    { value: "table_correspondance", label: "Table de correspondance" }
  ];

  const cacheQuestions = {};
  let selectedPath = QUIZ_MODULES[0].path;
  let selectedLabel = QUIZ_MODULES[0].label;

  function cloneQuestions(list) {
    return (list || []).map((q, idx) => ({
      id: q.id || `q${idx + 1}`,
      text: String(q.text ?? ""),
      type: q.type || "choix_multiple",
      options: Array.isArray(q.options) ? [...q.options] : [],
      source: q.source || selectedPath
    }));
  }

  function fallbackQuestions(label) {
    return [
      { id: "q1", text: `${label} - Question 1`, type: "choix_multiple", options: [], source: "fallback" },
      { id: "q2", text: `${label} - Question 2`, type: "cliquer_glisser", options: [], source: "fallback" },
      { id: "q3", text: `${label} - Question 3`, type: "table_correspondance", options: [], source: "fallback" }
    ];
  }

  function cleanText(raw) {
    return String(raw || "")
      .replace(/<!\[CDATA\[([\s\S]*?)\]\]>/g, "$1")
      .replace(/<[^>]+>/g, " ")
      .replace(/&nbsp;/gi, " ")
      .replace(/&amp;/gi, "&")
      .replace(/&lt;/gi, "<")
      .replace(/&gt;/gi, ">")
      .replace(/&quot;/gi, '"')
      .replace(/&#39;/gi, "'")
      .replace(/\s+/g, " ")
      .trim();
  }

  function detectTypeFromContent(hint, text) {
    const low = `${hint || ""} ${text || ""}`.toLowerCase();
    if (low.includes("drag") || low.includes("glisser") || low.includes("drop") || low.includes("dnd")) {
      return "cliquer_glisser";
    }
    if (low.includes("table") || low.includes("correspond") || low.includes("match")) {
      return "table_correspondance";
    }
    return "choix_multiple";
  }

  function parseXmlQuizDocument(xmlText, sourceUrl) {
    const out = [];
    const seen = new Set();
    try {
      const parser = new DOMParser();
      const xmlDoc = parser.parseFromString(xmlText, "text/xml");
      if (xmlDoc.querySelector("parsererror")) return out;

      const qNodes = Array.from(
        xmlDoc.querySelectorAll("question, item, slide, page, exercice, quizItem, step, problem")
      );

      for (const node of qNodes) {
        const titleEl = node.querySelector(
          "title, text, enonce, intitule, stem, prompt, label, header, qtext"
        );
        const rawCandidate = titleEl ? titleEl.textContent : node.getAttribute("title") || node.getAttribute("question") || "";
        const txt = cleanText(rawCandidate);
        if (!txt || txt.length < 4 || seen.has(txt)) continue;
        seen.add(txt);

        const options = Array.from(
          node.querySelectorAll("choice, option, answer, reponse, item, row, target")
        )
          .map((el) => cleanText(el.textContent))
          .filter((t) => t && t !== txt);

        const typeHint =
          node.getAttribute("type") ||
          node.getAttribute("kind") ||
          node.tagName ||
          "";

        out.push({
          id: node.getAttribute("id") || `q${out.length + 1}`,
          text: txt,
          type: detectTypeFromContent(typeHint, txt),
          options,
          source: sourceUrl
        });
      }

      if (out.length === 0) {
        const textNodes = Array.from(xmlDoc.querySelectorAll("text, t, p, span, label"));
        const combined = [];
        for (const tn of textNodes) {
          const val = cleanText(tn.textContent);
          if (val.length >= 5 && !seen.has(val)) {
            seen.add(val);
            combined.push(val);
          }
        }
        const questionLike = combined.filter(
          (line) =>
            line.includes("?") ||
            /^(?:q(?:uestion)?\s*\d+|ex(?:ercice)?\s*\d+|\d+[\).\s:-])/i.test(line)
        );
        const chosen = questionLike.length > 0 ? questionLike : combined.slice(0, 15);
        chosen.forEach((line, idx) => {
          out.push({
            id: `q${idx + 1}`,
            text: line,
            type: detectTypeFromContent("", line),
            options: [],
            source: sourceUrl
          });
        });
      }
    } catch (_) {}
    return out;
  }

  function parseJsOrJsonQuiz(rawText, sourceUrl) {
    const out = [];
    const seen = new Set();

    try {
      const cleaned = rawText
        .trim()
        .replace(/^\s*(?:export\s+)?(?:const|let|var)\s+[a-zA-Z0-9_$]+\s*=\s*/, "")
        .replace(/;\s*$/, "");
      const parsed = JSON.parse(cleaned);
      const arr = Array.isArray(parsed)
        ? parsed
        : parsed && typeof parsed === "object"
        ? parsed.questions || parsed.quiz || parsed.items || parsed.data || []
        : [];

      if (Array.isArray(arr)) {
        arr.forEach((item, idx) => {
          const txt = cleanText(
            typeof item === "string"
              ? item
              : item && (item.question || item.text || item.intitule || item.enonce || item.title || item.q)
          );
          if (!txt || seen.has(txt)) return;
          seen.add(txt);
          const opts = Array.isArray(item && (item.options || item.choices || item.reponses))
            ? (item.options || item.choices || item.reponses).map((o) => cleanText(typeof o === "string" ? o : o.text || o.label || ""))
            : [];
          out.push({
            id: String((item && item.id) || `q${idx + 1}`),
            text: txt,
            type: detectTypeFromContent(item && (item.type || item.kind), txt),
            options: opts.filter(Boolean),
            source: sourceUrl
          });
        });
        if (out.length > 0) return out;
      }
    } catch (_) {}

    const propRx = /(?:question|text|intitule|enonce|title|prompt|q)\s*:\s*["'`]([^"'`\\r\\n]{4,350})["'`]/gi;
    let m;
    while ((m = propRx.exec(rawText)) !== null) {
      const txt = cleanText(m[1]);
      if (!txt || seen.has(txt)) continue;
      seen.add(txt);
      out.push({
        id: `q${out.length + 1}`,
        text: txt,
        type: detectTypeFromContent("", txt),
        options: [],
        source: sourceUrl
      });
    }

    const xmlEmbeddedRx = /<question[\s\S]*?<\/question>|<item[\s\S]*?<\/item>/gi;
    let xm;
    while ((xm = xmlEmbeddedRx.exec(rawText)) !== null) {
      const sub = parseXmlQuizDocument(`<root>${xm[0]}</root>`, sourceUrl);
      sub.forEach((q) => {
        if (!seen.has(q.text)) {
          seen.add(q.text);
          q.id = `q${out.length + 1}`;
          out.push(q);
        }
      });
    }

    return out;
  }

  function parseHtmlQuiz(htmlText, sourceUrl) {
    const doc = new DOMParser().parseFromString(htmlText, "text/html");
    const out = [];
    const seen = new Set();

    const selectors = [
      "[data-question]",
      ".question-card",
      ".question-box",
      ".question-item",
      ".quiz-question",
      ".question",
      "fieldset"
    ];

    for (const sel of selectors) {
      const blocks = Array.from(doc.querySelectorAll(sel));
      for (const blk of blocks) {
        const heading = blk.querySelector("legend, .question-title, .question-text, .enonce, h2, h3, h4, p");
        const txt = cleanText(
          (blk.dataset && blk.dataset.question) || (heading ? heading.textContent : blk.textContent)
        );
        if (!txt || txt.length < 4 || seen.has(txt)) continue;
        seen.add(txt);
        const opts = Array.from(blk.querySelectorAll("label, li, .option, .choice"))
          .map((o) => cleanText(o.textContent))
          .filter(Boolean);
        out.push({
          id: blk.id || `q${out.length + 1}`,
          text: txt,
          type: detectTypeFromContent(blk.className, txt),
          options: opts,
          source: sourceUrl
        });
      }
      if (out.length > 0) return out;
    }

    Array.from(doc.querySelectorAll("h1, h2, h3, h4, p, li, label")).forEach((node) => {
      const txt = cleanText(node.textContent);
      if (
        (txt.includes("?") || /^(?:q(?:uestion)?\s*\d+|ex(?:ercice)?\s*\d+|\d+[\).\s:-])/i.test(txt)) &&
        !seen.has(txt)
      ) {
        seen.add(txt);
        out.push({
          id: `q${out.length + 1}`,
          text: txt,
          type: detectTypeFromContent("", txt),
          options: [],
          source: sourceUrl
        });
      }
    });

    return out;
  }

  async function tryFetchText(url) {
    try {
      const res = await fetch(url, { cache: "no-store" });
      if (!res.ok) return null;
      const txt = await res.text();
      return txt && txt.trim() ? txt : null;
    } catch (_) {
      return null;
    }
  }

  async function discoverAndParseModuleFiles(mod) {
    const folder = mod.folder;
    const collected = [];
    const seen = new Set();

    function mergeParsed(items) {
      for (const item of items) {
        if (!item.text || seen.has(item.text)) continue;
        seen.add(item.text);
        collected.push({
          ...item,
          id: `q${collected.length + 1}`
        });
      }
    }

    // 1. Explorer data/*.xml (page1.xml .. page25.xml + quiz.xml / data.xml)
    const xmlCandidates = [
      `${folder}/data/quiz.xml`,
      `${folder}/data/data.xml`,
      `${folder}/data/questions.xml`,
      `${folder}/quiz.xml`
    ];
    for (let i = 1; i <= 25; i++) {
      xmlCandidates.push(`${folder}/data/page${i}.xml`);
    }

    let consecutive404 = 0;
    for (const xmlUrl of xmlCandidates) {
      const xmlTxt = await tryFetchText(xmlUrl);
      if (!xmlTxt) {
        if (xmlUrl.includes("/data/page")) {
          consecutive404++;
          if (consecutive404 >= 3 && collected.length > 0) break;
        }
        continue;
      }
      consecutive404 = 0;
      mergeParsed(parseXmlQuizDocument(xmlTxt, xmlUrl));
    }
    if (collected.length > 0) return collected;

    // 2. Explorer les fichiers JS / JSON du module
    const jsJsonCandidates = [
      `${folder}/questions.json`,
      `${folder}/quiz.json`,
      `${folder}/data.json`,
      `${folder}/js/questions.js`,
      `${folder}/js/quiz.js`,
      `${folder}/js/data.js`,
      `${folder}/js/page.js`,
      `${folder}/questions.js`,
      `${folder}/quiz.js`
    ];

    for (const url of jsJsonCandidates) {
      const txt = await tryFetchText(url);
      if (!txt) continue;
      mergeParsed(parseJsOrJsonQuiz(txt, url));
      if (collected.length > 0) return collected;
    }

    // 3. Lire index.html + scripts référencés dans index.html
    const htmlTxt = await tryFetchText(mod.path);
    if (htmlTxt) {
      const doc = new DOMParser().parseFromString(htmlTxt, "text/html");
      const scriptSrcs = Array.from(doc.querySelectorAll("script[src]"))
        .map((s) => s.getAttribute("src"))
        .filter((src) => src && !/^https?:\/\//i.test(src));

      for (const relSrc of scriptSrcs) {
        const cleanRel = relSrc.replace(/^\.?\//, "");
        const scriptUrl = `${folder}/${cleanRel}`;
        const sTxt = await tryFetchText(scriptUrl);
        if (sTxt) {
          mergeParsed(parseJsOrJsonQuiz(sTxt, scriptUrl));
        }
      }
      if (collected.length > 0) return collected;

      mergeParsed(parseHtmlQuiz(htmlTxt, mod.path));
      if (collected.length > 0) return collected;
    }

    return fallbackQuestions(mod.label);
  }

  async function fetchModuleQuestions(mod) {
    if (cacheQuestions[mod.path] && cacheQuestions[mod.path].length > 0) {
      return cacheQuestions[mod.path];
    }
    const questions = await discoverAndParseModuleFiles(mod);
    cacheQuestions[mod.path] = questions;
    return questions;
  }

  function syncEditedQuestionToStore(box) {
    const qSel = box.querySelector("#questionListSelect");
    const typeSel = box.querySelector("#questionTypeSelect");
    const txtInp = box.querySelector("#questionTextInput");
    if (!qSel || !typeSel || !txtInp) return null;

    const list = cacheQuestions[selectedPath] || [];
    const found = list.find((q) => String(q.id) === String(qSel.value));
    if (!found) return null;

    found.text = txtInp.value;
    found.type = typeSel.value;

    const opt = qSel.options[qSel.selectedIndex];
    if (opt) {
      opt.textContent = `${qSel.selectedIndex + 1}. ${found.text}`;
    }
    return found;
  }

  function ensureBoxInQuizAdminTab() {
    const tabSection = document.getElementById("tab-quiz-admin");
    if (!tabSection) return null;

    let box = document.getElementById("quiz-admin-selector-box");
    if (box) {
      if (box.parentNode !== tabSection) tabSection.appendChild(box);
      return box;
    }

    box = document.createElement("div");
    box.id = "quiz-admin-selector-box";
    box.className = "card";
    box.style.marginTop = "14px";
    box.innerHTML = `
      <div style="display:flex;flex-wrap:wrap;align-items:center;gap:10px;margin-bottom:10px;">
        <label for="quizTargetSelect" style="font-weight:700;">Quiz à gérer :</label>
        <select id="quizTargetSelect" class="ctk-select" style="min-width:220px;"></select>
        <button type="button" id="btnModifierModule1" class="btn-primary">Modifier</button>
      </div>

      <div id="quizQuestionsEditorBox" style="display:none;padding-top:12px;border-top:1px dashed #cbd5e1;">
        <div style="display:flex;flex-wrap:wrap;align-items:center;gap:10px;margin-bottom:10px;">
          <label for="questionListSelect" style="font-weight:700;">Question :</label>
          <select id="questionListSelect" class="ctk-select" style="min-width:260px;max-width:520px;"></select>

          <label for="questionTypeSelect" style="font-weight:700;">Type de question :</label>
          <select id="questionTypeSelect" class="ctk-select"></select>
        </div>

        <div style="margin-bottom:10px;">
          <input type="text" id="questionTextInput" class="ctk-input" placeholder="Texte de la question sélectionnée..." style="width:100%;" />
        </div>

        <div id="questionOptionsPreview" style="margin-bottom:10px;font-size:0.85rem;color:#475569;"></div>

        <div style="display:flex;flex-wrap:wrap;align-items:center;gap:10px;">
          <button type="button" id="btnApplyExportQuiz" class="btn-secondary">Appliquer &amp; Exporter</button>
          <span id="quizEditorStatus" style="font-size:0.85rem;color:#334155;"></span>
        </div>
      </div>
    `;

    const quizSel = box.querySelector("#quizTargetSelect");
    QUIZ_MODULES.forEach((m) => {
      const opt = document.createElement("option");
      opt.value = m.path;
      opt.textContent = m.label;
      quizSel.appendChild(opt);
    });

    const typeSel = box.querySelector("#questionTypeSelect");
    QUESTION_TYPES.forEach((t) => {
      const opt = document.createElement("option");
      opt.value = t.value;
      opt.textContent = t.label;
      typeSel.appendChild(opt);
    });

    const lienInput = document.getElementById("qa-lien-quiz");
    if (lienInput && lienInput.value) {
      const matched = QUIZ_MODULES.find((m) => m.path === lienInput.value.trim());
      if (matched) quizSel.value = matched.path;
    }

    function renderQuestionDetails(q) {
      const optsBox = box.querySelector("#questionOptionsPreview");
      if (!optsBox) return;
      if (q && Array.isArray(q.options) && q.options.length > 0) {
        optsBox.textContent = `Choix / éléments (${q.options.length}) : ${q.options.join(" | ")}`;
      } else {
        optsBox.textContent = "";
      }
    }

    async function loadAndShowQuestions(openEditor) {
      const mod = QUIZ_MODULES.find((m) => m.path === quizSel.value) || QUIZ_MODULES[0];
      selectedPath = mod.path;
      selectedLabel = mod.label;
      window.activeQuizFile = mod.path;
      if (lienInput) lienInput.value = mod.path;

      const statusEl = box.querySelector("#quizEditorStatus");
      const editorPanel = box.querySelector("#quizQuestionsEditorBox");
      if (openEditor) editorPanel.style.display = "block";
      if (statusEl) statusEl.textContent = `Lecture des fichiers de ${mod.label}...`;

      const list = await fetchModuleQuestions(mod);
      const qSel = box.querySelector("#questionListSelect");
      const txtInp = box.querySelector("#questionTextInput");

      qSel.innerHTML = "";
      list.forEach((q, idx) => {
        const opt = document.createElement("option");
        opt.value = q.id;
        opt.textContent = `${idx + 1}. ${q.text}`;
        qSel.appendChild(opt);
      });

      if (list.length > 0) {
        qSel.value = list[0].id;
        const validType = QUESTION_TYPES.some((t) => t.value === list[0].type)
          ? list[0].type
          : "choix_multiple";
        typeSel.value = validType;
        txtInp.value = list[0].text;
        renderQuestionDetails(list[0]);
      }

      const srcInfo = list[0] && list[0].source ? ` (source : ${list[0].source})` : "";
      if (statusEl) {
        statusEl.textContent = `${list.length} question(s) chargée(s) — ${mod.label}${srcInfo}.`;
      }
    }

    quizSel.addEventListener("change", () => {
      loadAndShowQuestions(true);
    });

    box.querySelector("#btnModifierModule1").addEventListener("click", () => {
      loadAndShowQuestions(true);
    });

    box.querySelector("#questionListSelect").addEventListener("change", (e) => {
      const list = cacheQuestions[selectedPath] || [];
      const found = list.find((q) => String(q.id) === String(e.target.value));
      if (found) {
        const validType = QUESTION_TYPES.some((t) => t.value === found.type)
          ? found.type
          : "choix_multiple";
        typeSel.value = validType;
        box.querySelector("#questionTextInput").value = found.text;
        renderQuestionDetails(found);
      }
    });

    typeSel.addEventListener("change", () => {
      syncEditedQuestionToStore(box);
    });

    box.querySelector("#questionTextInput").addEventListener("input", () => {
      syncEditedQuestionToStore(box);
    });

    box.querySelector("#btnApplyExportQuiz").addEventListener("click", () => {
      const editedItem = syncEditedQuestionToStore(box);
      const currentList = cloneQuestions(cacheQuestions[selectedPath] || []);

      window.updatedQuizQuestions = {
        module: selectedLabel,
        path: selectedPath,
        updatedAt: new Date().toISOString(),
        questions: currentList
      };

      const blob = new Blob([JSON.stringify(window.updatedQuizQuestions, null, 2)], {
        type: "application/json;charset=utf-8"
      });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `quiz_${selectedLabel.toLowerCase().replace(/[^a-z0-9]+/gi, "_")}.json`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);

      const statusEl = box.querySelector("#quizEditorStatus");
      if (statusEl) {
        const qLabel = editedItem ? `"${editedItem.text.slice(0, 45)}"` : selectedLabel;
        statusEl.textContent = `Modifié : ${qLabel} (${currentList.length} question(s)).`;
      }
    });

    tabSection.appendChild(box);
    return box;
  }

  document.addEventListener("DOMContentLoaded", () => {
    ensureBoxInQuizAdminTab();
  });

  document.addEventListener("click", (e) => {
    const navBtn =
      e.target && e.target.closest ? e.target.closest('.nav-btn[data-tab="quiz-admin"]') : null;
    if (navBtn) {
      ensureBoxInQuizAdminTab();
    }
  });
})();
"""


def main() -> None:
    js_path = trouver_app_js(PROJECT_DIR)
    if not js_path or not js_path.exists():
        print("[ERREUR] app.js introuvable.")
        return

    bak_path = js_path.with_suffix(".js.bak_clean")
    if not bak_path.exists():
        shutil.copy2(js_path, bak_path)

    content = js_path.read_text(encoding="utf-8", errors="replace")
    pat = re.compile(
        r"\n*/\* ==================== SÉLECTEUR & ÉDITEUR QUIZ \(TAB AUTO-ÉVALUATION UNIQUEMENT\) ==================== \*/[\s\S]*$",
        re.MULTILINE,
    )
    content = pat.sub("", content)
    updated = content.rstrip() + construire_bloc_quiz_admin()
    js_path.write_text(updated, encoding="utf-8")
    print(f"[OK] app.js mis à jour : {js_path}")


if __name__ == "__main__":
    main()