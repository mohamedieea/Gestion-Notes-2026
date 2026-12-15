import os
import re

DOUBLE_SAVE_HELPER = r"""
// حفظ الأسئلة في Supabase + توفير نسخة JSON محلية للتعديل أو الاحتياط
async function enregistrerQuestionSupabaseEtLocal(questionData, filename = "questions_backup.json") {
  const client = window.supabaseClient || window.supabase;
  let supabaseOk = false;

  if (client && typeof client.from === "function" && questionData) {
    const payload = {
      module_path: questionData.module_path || window.currentModulePath || "default",
      module_label: questionData.module_label || questionData.module_path || "Module",
      question_id: String(questionData.question_id ?? questionData.id ?? Date.now()),
      order_index: Number(questionData.order_index ?? 0),
      question_type: questionData.question_type || questionData.type || "qcm",
      question_text: questionData.question_text || questionData.question || "",
      media_url: questionData.media_url || null,
      options_json: questionData.options_json || questionData.options || [],
      interaction_config: questionData.interaction_config || {},
      correct_answer_json: questionData.correct_answer_json || questionData.correct_answer || {},
      explanation: questionData.explanation || null,
      points: Number(questionData.points ?? 1),
      is_active: questionData.is_active !== false,
      updated_at: new Date().toISOString()
    };

    const { error } = await client
      .from("quiz_questions")
      .upsert([payload], { onConflict: "module_path,question_id" });

    if (error) {
      console.error("خطأ أثناء الحفظ في Supabase:", error);
    } else {
      supabaseOk = true;
      console.log("تم الحفظ في Supabase بنجاح.");
    }
  }

  // حفظ نسخة محلية في localStorage لتسهيل التعديل الفوري في الواجهة
  try {
    const key = "local_quiz_questions_" + (questionData?.module_path || window.currentModulePath || "default");
    const existing = JSON.parse(localStorage.getItem(key) || "[]");
    const idx = existing.findIndex(
      (item) => String(item.question_id ?? item.id) === String(questionData.question_id ?? questionData.id)
    );
    if (idx >= 0) {
      existing[idx] = questionData;
    } else {
      existing.push(questionData);
    }
    localStorage.setItem(key, JSON.stringify(existing, null, 2));
  } catch (e) {
    console.warn("تعذر الحفظ في localStorage:", e);
  }

  return supabaseOk;
}

// دالة مساعدة لتنزيل ملف JSON محلي عند الحاجة للتعديل اليدوي
function exporterJsonLocal(dataObj, filename = "questions_export.json") {
  const blob = new Blob([JSON.stringify(dataObj, null, 2)], { type: "application/json" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  URL.revokeObjectURL(url);
}
""".strip()


def patch_double_save(project_folder):
    if not os.path.isdir(project_folder):
        print(f"المجلد غير موجود: {project_folder}")
        return

    target_file = None
    for root, _, files in os.walk(project_folder):
        if "app.js" in files:
            target_file = os.path.join(root, "app.js")
            break

    if not target_file:
        print("لم يتم العثور على ملف app.js داخل المجلد.")
        return

    with open(target_file, "r", encoding="utf-8", errors="ignore") as f:
        code = f.read()

    if "enregistrerQuestionSupabaseEtLocal" not in code:
        code = code + "\n\n" + DOUBLE_SAVE_HELPER + "\n"

    # ربط استدعاء الحفظ داخل دالة Appliquer إن وجدت دون المساس ببقية المنطق
    if "await enregistrerQuestionSupabaseEtLocal(" not in code:
        pattern = re.compile(r"(function\s+\w*[Aa]ppliquer\w*\s*\([^)]*\)\s*\{)")
        if pattern.search(code):
            hook = "\n  if (typeof currentQuestionData !== 'undefined') { await enregistrerQuestionSupabaseEtLocal(currentQuestionData); }\n"
            code = pattern.sub(r"\1" + hook, code, count=1)

    with open(target_file, "w", encoding="utf-8") as f:
        f.write(code)

    print(f"تم تحديث الملف بنجاح: {target_file}")


if __name__ == "__main__":
    # بدّل المسار بمسار مجلد مشروعك الحقيقي
    folder_path = r"C:\Users\mohamed\Documents\GitHub\Gestion-Notes-2026"
    patch_double_save(folder_path)