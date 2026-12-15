import os
import re

PROJECT_DIR = r"C:\Users\mohamed\Documents\GitHub\Gestion-Notes-2026"

SYNC_BLOCK = r"""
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
""".strip()


def apply_patch(project_dir):
    if not os.path.isdir(project_dir):
        print(f"المجلد غير موجود: {project_dir}")
        return

    updated = []
    for root, _, files in os.walk(project_dir):
        for fname in files:
            if not fname.endswith(".js"):
                continue

            fpath = os.path.join(root, fname)
            with open(fpath, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()

            if not re.search(r"(quiz|questions|appliquer|apercu|aperçu|eleve|élève|module)", content, re.IGNORECASE):
                continue

            changed = False

            if "chargerQuestionsAvecFallback" not in content or "enregistrerQuestionSupabaseEtLocal" not in content:
                content = content + "\n\n" + SYNC_BLOCK + "\n"
                changed = True

            if "await enregistrerQuestionSupabaseEtLocal(" not in content:
                appliquer_pattern = re.compile(r"((?:async\s+)?function\s+\w*[Aa]ppliquer\w*\s*\([^)]*\)\s*\{)")
                if appliquer_pattern.search(content):
                    hook = "\n  if (typeof currentQuestion === 'object' && currentQuestion) { await enregistrerQuestionSupabaseEtLocal(currentQuestion, false); }\n"
                    content = appliquer_pattern.sub(r"\1" + hook, content, count=1)
                    changed = True

            if changed:
                with open(fpath, "w", encoding="utf-8") as f:
                    f.write(content)
                updated.append(fpath)

    if updated:
        print("تم تحديث الملفات بنجاح:")
        for p in updated:
            print(" -", p)
    else:
        print("لم يتم تعديل أي ملف؛ تحقق من المسار أو محتوى ملفات JS.")


if __name__ == "__main__":
    apply_patch(PROJECT_DIR)