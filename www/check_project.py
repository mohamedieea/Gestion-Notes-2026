import os
import re
from pathlib import Path

# غيّر المسار إذا كان السكريبت خارج مجلد المشروع
PROJECT_DIR = Path(".")

# الامتدادات التي سيتم فحصها
EXTENSIONS = {".js", ".html", ".htm", ".json", ".xml"}

# المجلدات التي نتجاهلها
IGNORE_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv"}

# أنماط نبحث عنها (القديمة مقابل Supabase)
PATTERNS = {
    "Old XML / Module1 / page1": re.compile(r"(page1\.xml|page2\.xml|Module1|Module2|\.xml)", re.IGNORECASE),
    "Supabase usage": re.compile(r"(supabase|createClient|\.from\(|upsert|update\()", re.IGNORECASE),
    "Local fallback / mock": re.compile(r"(localStorage|sessionStorage|mock|fallback)", re.IGNORECASE),
}

def scan_project(root_dir: Path):
    findings = {k: [] for k in PATTERNS}
    scanned_files = 0

    for current_root, dirs, files in os.walk(root_dir):
        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]

        for filename in files:
            filepath = Path(current_root) / filename
            if filepath.suffix.lower() not in EXTENSIONS:
                continue
            if filepath.name == Path(__file__).name:
                continue

            scanned_files += 1
            try:
                content = filepath.read_text(encoding="utf-8", errors="ignore")
            except Exception as e:
                print(f"[!] تعذر قراءة {filepath}: {e}")
                continue

            for line_num, line in enumerate(content.splitlines(), start=1):
                for label, pattern in PATTERNS.items():
                    if pattern.search(line):
                        findings[label].append((str(filepath), line_num, line.strip()))

    print(f"تم فحص {scanned_files} ملف.\n" + "=" * 60)

    for label, matches in findings.items():
        print(f"\n### {label} ({len(matches)} نتيجة)")
        if not matches:
            print("  - لا يوجد")
        for path, line_no, text in matches[:30]:  # عرض أول 30 نتيجة لكل صنف
            print(f"  [{path}:{line_no}] {text}")
        if len(matches) > 30:
            print(f"  ... و {len(matches) - 30} نتيجة إضافية")

if __name__ == "__main__":
    scan_project(PROJECT_DIR)