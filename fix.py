import shutil
from pathlib import Path
from bs4 import BeautifulSoup

INDEX_FILE = Path("index.html")

if not INDEX_FILE.exists():
    print("[!] ما لقيتش 'index.html' فهاد المجلد. تأكد أن السكريبت داخل نفس المجلد.")
    exit(1)

# 1. نسخة احتياطية
backup_file = INDEX_FILE.with_name("index.bak.html")
shutil.copy2(INDEX_FILE, backup_file)
print(f"[✓] تم حفظ نسخة احتياطية: {backup_file}")

# 2. قراءة وتنظيف عناصر Modifier
soup = BeautifulSoup(INDEX_FILE.read_text(encoding="utf-8", errors="ignore"), "html.parser")
removed_count = 0

for tag in soup.find_all(["button", "div", "section", "a", "form"]):
    tag_id = (tag.get("id") or "").lower()
    tag_class = " ".join(tag.get("class") or []).lower()
    tag_text = tag.get_text(" ", strip=True).lower()

    if any(k in tag_id or k in tag_class for k in ["modifier", "edit-modal", "question-editor", "quiz-editor"]):
        tag.decompose()
        removed_count += 1
    elif tag.name in ["button", "a"] and tag_text in ["modifier", "modifier les questions", "éditer", "editer"]:
        tag.decompose()
        removed_count += 1

# 3. تفعيل القوائم وزر Enregistrer
save_button = None
for select in soup.find_all("select"):
    if select.has_attr("disabled"):
        del select["disabled"]

for btn in soup.find_all("button"):
    txt = btn.get_text(" ", strip=True).lower()
    if any(w in txt for w in ["enregistrer", "sauvegarder", "valider"]):
        if btn.has_attr("disabled"):
            del btn["disabled"]
        if save_button is None:
            save_button = btn

# 4. إضافة كود JavaScript بسيط لحفظ اختيار الكويز في localStorage عند الضغط على Enregistrer
if save_button and not soup.find("script", id="student-quiz-save-script"):
    if not save_button.get("id"):
        save_button["id"] = "btn-enregistrer-quiz"
    btn_id = save_button["id"]

    script_tag = soup.new_tag("script", id="student-quiz-save-script")
    script_tag.string = f"""
document.addEventListener("DOMContentLoaded", function () {{
  const btn = document.getElementById("{btn_id}");
  if (!btn) return;

  btn.addEventListener("click", function () {{
    const selectEl = document.querySelector("select");
    const checkedRadio = document.querySelector('input[name="quiz"]:checked');
    const selectedValue = selectEl ? selectEl.value : (checkedRadio ? checkedRadio.value : "");

    if (!selectedValue) {{
      alert("عفاك اختار الكويز أولاً قبل الحفظ.");
      return;
    }}

    localStorage.setItem("selected_quiz_module", selectedValue);
    alert("تم حفظ اختيار التلميذ: " + selectedValue);
  }});
}});
"""
    if soup.body:
        soup.body.append(script_tag)
    else:
        soup.append(script_tag)

INDEX_FILE.write_text(str(soup), encoding="utf-8")
print(f"[✓] تم تحديث index.html وحذف {removed_count} عنصر خاص بـ Modifier.")