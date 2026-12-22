import json
import re
from pathlib import Path
from PIL import Image, ImageDraw

# قواميس رسم بسيطة لأيقونات Word و QCM الشائعة حسب الكلمات المفتاحية في الاسم أو السياق
WORD_QCM_KEYWORDS = {
    "bold": "B",
    "italic": "I",
    "underline": "U",
    "check": "✓",
    "correct": "✓",
    "wrong": "✕",
    "error": "✕",
    "table": "⊞",
    "doc": "📄",
    "document": "📄",
    "page": "📃",
    "print": "🖨",
    "save": "💾",
    "align": "≡",
    "list": "•≡",
    "next": "→",
    "prev": "←",
    "timer": "⏱",
    "score": "★",
    "help": "?"
}

def detect_symbol_and_label(asset_path: str, context: str):
    combined = f"{asset_path} {context}".lower()
    for kw, symbol in WORD_QCM_KEYWORDS.items():
        if re.search(rf"\b{re.escape(kw)}\b", combined):
            return symbol, kw
    stem = Path(asset_path.split("?")[0]).stem
    clean_label = re.sub(r"[-_]+", " ", stem).strip()[:18] or "QCM"
    return clean_label[:2].upper(), clean_label

def is_icon_like(asset_path: str, context: str) -> bool:
    ext = Path(asset_path.split("?")[0]).suffix.lower()
    if ext in {".svg", ".ico"}:
        return True
    text = f"{asset_path} {context}".lower()
    icon_hints = ["icon", "ico", "btn", "badge", "check", "wrong", "arrow", "bold", "italic", "underline", "align", "table", "save", "print"]
    return any(h in text for h in icon_hints)

def generate_svg_icon(target_path: Path, symbol: str, label: str):
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128" width="128" height="128">
  <rect x="8" y="8" width="112" height="112" rx="22" fill="#EEF4FF" stroke="#2563EB" stroke-width="5"/>
  <text x="64" y="72" text-anchor="middle" dominant-baseline="middle" font-family="Arial, sans-serif" font-size="44" font-weight="bold" fill="#1E3A8A">{symbol}</text>
  <text x="64" y="106" text-anchor="middle" font-family="Arial, sans-serif" font-size="13" fill="#475569">{label[:14]}</text>
</svg>
'''
    target_path.parent.mkdir(parents=True, exist_ok=True)
    target_path.write_text(svg, encoding="utf-8")

def generate_raster_placeholder(target_path: Path, symbol: str, label: str, icon_mode: bool):
    target_path.parent.mkdir(parents=True, exist_ok=True)
    size = (128, 128) if icon_mode else (800, 450)
    bg_color = (238, 244, 255) if icon_mode else (248, 250, 252)
    border_color = (37, 99, 235) if icon_mode else (148, 163, 184)
    text_color = (30, 58, 138)

    img = Image.new("RGB", size, bg_color)
    draw = ImageDraw.Draw(img)
    pad = 8 if icon_mode else 20
    draw.rounded_rectangle([pad, pad, size[0] - pad, size[1] - pad], radius=18, outline=border_color, width=4)

    title_text = symbol if icon_mode else f"Word QCM: {label}"
    draw.text((size[0] // 2, size[1] // 2 - 10), title_text, fill=text_color, anchor="mm")
    if not icon_mode:
        draw.text((size[0] // 2, size[1] // 2 + 25), f"File: {target_path.name}", fill=(100, 116, 139), anchor="mm")

    ext = target_path.suffix.lower()
    if ext in {".jpg", ".jpeg"}:
        img.save(target_path, format="JPEG", quality=88)
    elif ext == ".webp":
        img.save(target_path, format="WEBP", quality=88)
    else:
        img.save(target_path, format="PNG")

def build_missing_assets(audit_file="asset_audit.json", prompts_file="generation_prompts.txt"):
    data = json.loads(Path(audit_file).read_text(encoding="utf-8"))
    missing = [item for item in data.get("items", []) if not item.get("file_exists")]

    created_count = 0
    prompt_lines = []

    for item in missing:
        target = Path(item["resolved_target"])
        ext = target.suffix.lower()
        symbol, label = detect_symbol_and_label(item["asset_path"], item.get("context", ""))
        icon_mode = is_icon_like(item["asset_path"], item.get("context", ""))

        if ext == ".svg":
            generate_svg_icon(target, symbol, label)
            created_count += 1
        elif ext in {".png", ".jpg", ".jpeg", ".webp", ".gif"}:
            generate_raster_placeholder(target, symbol, label, icon_mode)
            created_count += 1

        if not icon_mode:
            prompt_lines.append(
                f"الملف: {item['asset_path']} | المسار: {target}\n"
                f"السياق: {item.get('context', '').replace(chr(10), ' | ')}\n"
                f"برومبت الصورة: Clear educational illustration for a Microsoft Word multiple-choice quiz (QCM) showing '{label}', clean modern UI style, high contrast, no clutter.\n"
                + "-" * 60
            )

    Path(prompts_file).write_text("\n".join(prompt_lines), encoding="utf-8")
    print(f"تم إنشاء {created_count} ملفاً ناقصاً تلقائياً.")
    print(f"تم حفظ أوصاف الصور التوضيحية في: {Path(prompts_file).resolve()}")

if __name__ == "__main__":
    build_missing_assets("asset_audit.json", "generation_prompts.txt")