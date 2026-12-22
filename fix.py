import json
import re
import shutil
import sys
from pathlib import Path
from typing import Callable, List

CONFIG_FILE = Path("security_config.json")
DEFAULT_PIN = "2412"

# صفحات ممنوع فيها remise à zéro / mise à zéro
NO_RESET_PAGES = {
    "tableau_de_bord",
    "gestion_de_classe",
    "gestion_des_notes",
    "saisir_des_notes",
    "cahier_de_texte",
}

# العمليات المحمية بكلمة السر
PROTECTED_ACTIONS = {
    "supprimer_eleve",
    "reinitialiser_classes",
    "appliquer",
    "enregistrer",
    "alertes",
    "mise_a_jour_posts",
}

# ملفات/مجلدات لا يجب لمسها أبداً
SKIP_DIRS = {".git", "node_modules", "__pycache__", "backups_pin_patch"}


def load_pin() -> str:
    if CONFIG_FILE.exists():
        try:
            data = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
            pin = str(data.get("admin_pin", DEFAULT_PIN)).strip()
            if pin:
                return pin
        except (json.JSONDecodeError, OSError):
            pass
    save_pin(DEFAULT_PIN)
    return DEFAULT_PIN


def save_pin(new_pin: str) -> None:
    cleaned = new_pin.strip()
    if not cleaned:
        raise ValueError("كلمة السر لا يمكن أن تكون فارغة.")
    CONFIG_FILE.write_text(
        json.dumps({"admin_pin": cleaned}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def verify_pin(prompt_fn: Callable[[str], str] = input) -> bool:
    return prompt_fn("Mot de passe requis: ").strip() == load_pin()


def change_pin(new_pin: str, prompt_fn: Callable[[str], str] = input) -> bool:
    if not verify_pin(prompt_fn):
        return False
    save_pin(new_pin)
    return True


def guard_action(action_key: str, callback: Callable, prompt_fn: Callable[[str], str] = input):
    normalized = re.sub(r"[^a-z0-9]+", "_", action_key.lower()).strip("_")
    if normalized in PROTECTED_ACTIONS and not verify_pin(prompt_fn):
        raise PermissionError(f"Mot de passe incorrect pour: {action_key}")
    return callback()


def _normalize_key(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")


def patch_html_file(file_path: Path, backup_root: Path) -> bool:
    page_key = _normalize_key(file_path.stem)
    is_controle_tpi = "tpi" in page_key and "controle" in page_key

    content = file_path.read_text(encoding="utf-8")
    original = content

    # 1) حذف mise à zéro و vider la classe نهائياً
    for label in [r"mise\s*[àa]\s*z[ée]ro", r"vider\s+la\s+classe"]:
        content = re.sub(
            rf"<button[^>]*>.*?{label}.*?</button>",
            "",
            content,
            flags=re.IGNORECASE | re.DOTALL,
        )

    # 2) حذف remise à zéro خارج contrôle TPI
    if not is_controle_tpi and (
        page_key in NO_RESET_PAGES or any(k in page_key for k in NO_RESET_PAGES)
    ):
        content = re.sub(
            r"<button[^>]*>.*?remise\s*[àa]\s*z[ée]ro.*?</button>",
            "",
            content,
            flags=re.IGNORECASE | re.DOTALL,
        )

    # 3) إزالة suivi des posts و statistiques
    for mod in [r"suivi\s+des\s+posts", r"statistiques"]:
        content = re.sub(
            rf"<(button|a|li|section|div)[^>]*>.*?{mod}.*?</\1>",
            "",
            content,
            flags=re.IGNORECASE | re.DOTALL,
        )

    # 4) وسم الأزرار المحمية بكلمة السر دون لمس سكربتات Supabase
    protected_labels = [
        r"supprimer\s+[ée]l[èe]ve",
        r"r[ée]initialiser\s+les\s+classes",
        r"appliquer",
        r"enregistrer",
        r"alertes?",
        r"mise\s*[àa]\s*jour\s+des\s+posts",
    ]
    for label in protected_labels:
        content = re.sub(
            rf"(<button(?![^>]*data-pin-required=)[^>]*>.*?{label}.*?</button>)",
            r'<span data-pin-required="true">\1</span>',
            content,
            flags=re.IGNORECASE | re.DOTALL,
        )

    if content == original:
        return False

    backup_target = backup_root / file_path.name
    backup_target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(file_path, backup_target)

    file_path.write_text(content, encoding="utf-8")
    return True


def patch_project_ui(project_dir: str) -> List[str]:
    root = Path(project_dir)
    if not root.exists():
        raise FileNotFoundError(f"المسار غير موجود: {project_dir}")

    backup_root = root / "backups_pin_patch"
    modified: List[str] = []

    for html_file in root.rglob("*.html"):
        if any(part in SKIP_DIRS for part in html_file.parts):
            continue
        if patch_html_file(html_file, backup_root):
            modified.append(str(html_file))

    return modified


if __name__ == "__main__":
    load_pin()  # يضمن إنشاء security_config.json بالقيمة 2412 إن لم يكن موجوداً
    target_dir = sys.argv[1] if len(sys.argv) > 1 else "."
    changed = patch_project_ui(target_dir)
    print("PIN actuel:", load_pin())
    print("الملفات المعدلة:", changed)