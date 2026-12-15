import os
import re

SUPABASE_FETCH_HELPER = """
// جلب الأسئلة المعدلة من Supabase لـ module_path محدد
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

    if (error) {
      console.warn("تعذر جلب الأسئلة من Supabase:", error);
      return null;
    }

    if (!Array.isArray(data) || data.length === 0) {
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
    console.warn("خطأ غير متوقع أثناء قراءة Supabase:", err);
    return null;
  }
}
""".strip()


def patch_quiz_files(project_folder):
    if not os.path.isdir(project_folder):
        print(f"المجلد غير موجود: {project_folder}")
        return

    updated_files = []

    for root, _, files in os.walk(project_folder):
        for fname in files:
            if not fname.endswith((".js", ".html")):
                continue

            fpath = os.path.join(root, fname)
            with open(fpath, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()

            # نستهدف الملفات التي تتعامل مع الكويز أو الأسئلة
            if not re.search(r"(quiz|questions|chargerQuestionsDepuisSupabase)", content, re.IGNORECASE):
                continue

            modified = False

            if "chargerQuestionsDepuisSupabase" not in content:
                if fname.endswith(".js"):
                    content = content + "\n\n" + SUPABASE_FETCH_HELPER + "\n"
                    modified = True
                elif fname.endswith(".html") and "</body>" in content:
                    script_block = f"\n<script>\n{SUPABASE_FETCH_HELPER}\n</script>\n"
                    content = content.replace("</body>", script_block + "</body>", 1)
                    modified = True

            if modified:
                with open(fpath, "w", encoding="utf-8") as f:
                    f.write(content)
                updated_files.append(fpath)

    if updated_files:
        print("تمت إضافة دالة القراءة من Supabase إلى الملفات التالية:")
        for p in updated_files:
            print(" -", p)
    else:
        print("لم يتم تعديل أي ملف؛ تأكد من مسار المشروع أو أرسل كود تحميل الأسئلة في الكويز.")


if __name__ == "__main__":
    # بدّل المسار بمسار مجلد مشروعك الحقيقي
    folder_path = r"C:\Users\mohamed\Documents\GitHub\Gestion-Notes-2026"
    patch_quiz_files(folder_path)