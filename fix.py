import os

PROJECT_DIR = r"C:\Users\mohamed\Documents\GitHub\Gestion-Notes-2026"
SUPABASE_URL = "https://jvmvzmexysifivrlmqfm.supabase.co"
SUPABASE_KEY = "sb_publishable_dSf-6hXaFtJXB6eOC6EUsQ_uHxbYnB6"

SUPABASE_BLOCK = f"""
// === SUPABASE QUIZ SYNC (SANS EXPORT JSON LOCAL) ===
const QUIZ_SB_URL = "{SUPABASE_URL}";
const QUIZ_SB_KEY = "{SUPABASE_KEY}";
const quizSupabase = window.supabase
  ? window.supabase.createClient(QUIZ_SB_URL, QUIZ_SB_KEY)
  : null;

async function fetchQuizQuestions(modulePath = "Module1") {{
  if (!quizSupabase) return [];
  const {{ data, error }} = await quizSupabase
    .from("quiz_questions")
    .select("*")
    .eq("module_path", modulePath)
    .eq("is_active", true)
    .order("order_index", {{ ascending: true }});

  if (error) {{
    console.error("Erreur lecture quiz_questions:", error);
    return [];
  }}
  return data || [];
}}

async function saveQuizQuestion(payload) {{
  if (!quizSupabase) return null;
  const {{ data, error }} = await quizSupabase
    .from("quiz_questions")
    .upsert(payload, {{ onConflict: "module_path,question_id" }})
    .select();

  if (error) {{
    console.error("Erreur sauvegarde quiz_questions:", error);
    return null;
  }}
  return data;
}}
// === FIN SUPABASE QUIZ SYNC ===
"""


def inject_into_file(file_path: str) -> None:
  if not os.path.isfile(file_path):
    print(f"Fichier introuvable : {file_path}")
    return

  with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
    content = f.read()

  marker = "// === SUPABASE QUIZ SYNC (SANS EXPORT JSON LOCAL) ==="
  if marker in content:
    print(f"Déjà présent dans : {file_path}")
    return

  if file_path.lower().endswith(".html"):
    script_tag = f"<script>\n{SUPABASE_BLOCK}\n</script>\n"
    if "</body>" in content:
      new_content = content.replace("</body>", f"{script_tag}</body>", 1)
    else:
      new_content = content + "\n" + script_tag
  else:
    new_content = SUPABASE_BLOCK + "\n" + content

  with open(file_path, "w", encoding="utf-8") as f:
    f.write(new_content)

  print(f"Mis à jour avec succès : {file_path}")


def main() -> None:
  targets = [
      os.path.join(PROJECT_DIR, "index.html"),
      os.path.join(PROJECT_DIR, "www", "js", "student_quiz.js"),
      os.path.join(PROJECT_DIR, "www", "js", "app.js"),
  ]
  for path in targets:
    inject_into_file(path)


if __name__ == "__main__":
  main()