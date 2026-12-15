import os
import re

HELPER_CODE = r"""
// قراءة الأسئلة من Supabase أولاً مع الاحتفاظ بملفات JSON كاحتياط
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

    if (error || !Array.isArray(data) || data.length === 0) {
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
    console.warn("تعذر قراءة الأسئلة من Supabase:", err);
    return null;
  }
}
""".strip()


def patch_student_quiz_reader(project_folder):
    if not os.path.isdir(project_folder):
        print(f"المجلد غير موجود: {project_folder}")
        return

    patched = []

    for root, _, files in os.walk(project_folder):
        for fname in files:
            if not fname.endswith(".js"):
                continue

            fpath = os.path.join(root, fname)
            with open(fpath, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()

            # نستهدف الملفات المرتبطة بالكويز أو الأسئلة
            if not re.search(r"(quiz|questions|aper[cç]u|eleve|élève)", content, re.IGNORECASE):
                continue

            changed = False

            if "chargerQuestionsDepuisSupabase" not in content:
                content = content + "\n\n" + HELPER_CODE + "\n"
                changed = True

            # إضافة استدعاء احتياطي آمن داخل دوال تحميل الأسئلة إن وجدت
            if "await chargerQuestionsDepuisSupabase(" not in content:
                content = re.sub(
                    r"(async\s+function\s+\w*(?:Load|Charger|Get|Fetch)\w*Questions\w*\s*\(([^)]*)\)\s*\{)",
                    lambda m: (
                        f"{m.group(1)}\n"
                        f"  const __supaQuestions = await chargerQuestionsDepuisSupabase("
                        f"{(m.group(2).split(',')[0].strip() or 'window.currentModulePath')});\n"
                        f"  if (__supaQuestions && __supaQuestions.length > 0) return __supaQuestions;"
                    ),
                    content,
                    count=1
                )
                changed = True

            if changed:
                with open(fpath, "w", encoding="utf-8") as f:
                    f.write(content)
                patched.append(fpath)

    if patched:
        print("تم تحديث الملفات التالية بنجاح:")
        for p in patched:
            print(" -", p)
    else:
        print("لم يتم العثور على ملفات كويز مطابقة؛ تأكد من مسار المجلد.")


if __name__ == "__main__":
    # بدّل هذا المسار بمسار مجلد مشروعك الحقيقي
    folder_path = r"C:\Users\mohamed\Documents\GitHub\Gestion-Notes-2026"
    patch_student_quiz_reader(folder_path)