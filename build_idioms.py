import json
import unicodedata
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
RAW_PATH = DATA_DIR / "ca_dao.txt"
OUT_PATH = DATA_DIR / "idioms_proverbs.json"

TARGET_PER_LEVEL = 1000


def normalize_text(text: str) -> str:
    return unicodedata.normalize("NFC", " ".join(text.strip().lower().split()))


def build_idioms():
    if not RAW_PATH.exists():
        print(f"[LỖI] Không tìm thấy {RAW_PATH}.")
        return

    seen: set[str] = set()
    entries: list[dict] = []

    # 1. Giữ lại các câu cũ trong idioms_proverbs.json (nếu có)
    if OUT_PATH.exists():
        try:
            with OUT_PATH.open("r", encoding="utf-8") as f:
                old_data = json.load(f)
                for item in old_data:
                    text = normalize_text(item.get("text", ""))
                    if text and text not in seen:
                        seen.add(text)
                        entries.append({
                            "text": text,
                            "freq": int(item.get("freq", 1000)),
                            "meaning": item.get("meaning", "").strip(),
                        })
        except json.JSONDecodeError:
            pass

    # 2. Đọc file ca_dao.txt và tách theo dấu "**"
    raw_content = RAW_PATH.read_text(encoding="utf-8")
    blocks = raw_content.split("**")

    for block in blocks:
        lines = [line.strip() for line in block.splitlines() if line.strip()]
        if not lines:
            continue
        merged = " ".join(lines)
        text = normalize_text(merged)
        if not text or text in seen:
            continue
        seen.add(text)
        entries.append({
            "text": text,
            "freq": 500,
            "meaning": "",
        })

    # 3. Sắp xếp theo độ dài câu (ngắn -> Dễ, vừa -> Trung bình, dài -> Khó)
    entries.sort(key=lambda x: (len(x["text"].split()), len(x["text"]), x["text"]))

    total = len(entries)
    if total == 0:
        print("[LỖI] Không có dữ liệu hợp lệ.")
        return

    if total >= TARGET_PER_LEVEL * 3:
        basic = entries[:TARGET_PER_LEVEL]
        intermediate = entries[TARGET_PER_LEVEL : TARGET_PER_LEVEL * 2]
        advanced = entries[TARGET_PER_LEVEL * 2 : TARGET_PER_LEVEL * 3]
    else:
        chunk = total // 3
        basic = entries[:chunk]
        intermediate = entries[chunk : chunk * 2]
        advanced = entries[chunk * 2 :]

    result: list[dict] = []
    for level_name, group in [
        ("basic", basic),
        ("intermediate", intermediate),
        ("advanced", advanced),
    ]:
        for item in group:
            result.append({
                "text": item["text"],
                "level": level_name,
                "freq": item["freq"],
                "meaning": item["meaning"],
            })

    with OUT_PATH.open("w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    print(f"Hoàn tất! Tổng cộng: {len(result)} câu")
    print(f"  - basic (Dễ): {len(basic)} câu")
    print(f"  - intermediate (Trung bình): {len(intermediate)} câu")
    print(f"  - advanced (Khó): {len(advanced)} câu")


if __name__ == "__main__":
    build_idioms()