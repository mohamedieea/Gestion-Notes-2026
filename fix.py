import os
import re

def patch_app_js(project_folder):
    target_file = None
    for root, _, files in os.walk(project_folder):
        if "app.js" in files:
            target_file = os.path.join(root, "app.js")
            break

    if not target_file:
        print("لم يتم العثور على ملف app.js داخل المجلد.")
        return

    with open(target_file, "r", encoding="utf-8") as f:
        code = f.read()

    supabase_helper = """
// حفظ أو تحديث سؤال في جدول quiz_questions داخل Supabase
async function sauvegarderQuestionSupabase(questionData) {
  const client = window.supabaseClient || window.supabase;
  if (!client || typeof client.from !== "function") {
    console.warn("عميل Supabase غير مهيأ بعد.");
    return null;
  }

  const payload = {
    module_path: questionData.module_path,
    module_label: questionData.module_label || questionData.module_path,
    question_id: String(questionData.question_id),
    order_index: Number(questionData.order_index || 0),
    question_type: questionData.question_type || "qcm",
    question_text: questionData.question_text || "",
    media_url: questionData.media_url || null,
    options_json: questionData.options_json || [],
    interaction_config: questionData.interaction_config || {},
    correct_answer_json: questionData.correct_answer_json || {},
    explanation: questionData.explanation || null,
    points: Number(questionData.points ?? 1),
    is_active: questionData.is_active !== false,
    updated_at: new Date().toISOString()
  };

  const { data, error } = await client
    .from("quiz_questions")
    .upsert([payload], { onConflict: "module_path,question_id" })
    .select();

  if (error) {
    console.error("خطأ أثناء الحفظ في Supabase:", error);
    return null;
  }

  console.log("تم حفظ السؤال في Supabase بنجاح:", data);
  return data;
}
""".strip()

    if "sauvegarderQuestionSupabase" not in code:
        code = code + "\n\n" + supabase_helper + "\n"

    # ربط تلقائي إذا وُجدت دالة أو زر خاص بـ Appliquer
    if "await sauvegarderQuestionSupabase(" not in code:
        hook_snippet = "\n  if (typeof currentQuestionData !== 'undefined') { await sauvegarderQuestionSupabase(currentQuestionData); }\n"
        pattern = re.compile(r"(function\s+\w*[Aa]ppliquer\w*\s*\([^)]*\)\s*\{)")
        if pattern.search(code):
            code = pattern.sub(r"\1" + hook_snippet, code, count=1)

    with open(target_file, "w", encoding="utf-8") as f:
        f.write(code)

    print(f"تم تحديث الملف بنجاح: {target_file}")


if __name__ == "__main__":
    # بدّل المسار بمسار مجلد مشروعك الحقيقي على الحاسوب
    folder_path = r"C:\Users\mohamed\Documents\GitHub\Gestion-Notes-2026"
    patch_app_js(folder_path)