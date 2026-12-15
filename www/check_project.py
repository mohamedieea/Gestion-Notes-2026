import re
import shutil
from pathlib import Path
from bs4 import BeautifulSoup

# 1. حدد اسم ملف الإدارة (مثلاً admin.html أو index.html)
HTML_FILE = Path("admin.html")

if not HTML_FILE.exists():
    print(f"[!] الملف '{HTML_FILE}' غير موجود. تأكد من كتابة الاسم الصحيح في السطر 7.")
    exit(1)

# 2. إنشاء نسخة احتياطية قبل أي تعديل
backup_file = HTML_FILE.with_suffix(".html.bak")
shutil.copy2(HTML_FILE, backup_file)
print(f"[✓] تم إنشاء نسخة احتياطية: {backup_file}")

html_content = HTML_FILE.read_text(encoding="utf-8")
soup = BeautifulSoup(html_content, "html.parser")

# 3. حذف الأزرار والأقسام الخاصة بالتعديل (Modifier / Éditeur de questions)
removed_count = 0

# البحث عن العناصر التي تحتوي على كلمات مفتاحية خاصة بالتعديل
keywords = ["modifier", "éditer", "editer", "edit-section", "question-editor", "quiz-editor"]

for tag in soup.find_all(["button", "div", "section", "a"]):
    tag_id = (tag.get("id") or "").lower()
    tag_class = " ".join(tag.get("class") or []).lower()
    tag_text = tag.get_text(strip=True).lower()

    # حذف زر Modifier أو حاوية التعديل
    if any(kw in tag_id or kw in tag_class for kw in ["modifier", "edit-modal", "question-editor", "quiz-editor"]):
        tag.decompose()
        removed_count += 1
    elif tag.name in ["button", "a"] and tag_text in ["modifier", "modifier les questions", "éditer"]:
        tag.decompose()
        removed_count += 1

# 4. التأكد من أن قوائم الاختيار (select) وزر الحفظ (Enregistrer) مفعّلة وغير معطلة
for select in soup.find_all("select"):
    if select.has_attr("disabled"):
        del select["disabled"]

for btn in soup.find_all("button"):
    if "enregistrer" in btn.get_text(strip=True).lower() or "sauvegarder" in btn.get_text(strip=True).lower():
        if btn.has_attr("disabled"):
            del btn["disabled"]

# 5. حفظ التغييرات في الملف
HTML_FILE.write_text(str(soup), encoding="utf-8")
print(f"[✓] تم تنظيف الملف وحذف {removed_count} عنصر خاص بالتعديل.")
print("[✓] الواجهة الآن مقتصرة على اختيار الكويز وحفظ الرابط للتلميذ.")