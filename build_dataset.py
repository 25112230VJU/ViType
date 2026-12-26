import json
import unicodedata
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

RAW_TXT = DATA_DIR / "vietnamese_dict_raw.txt"  # File từ điển gốc bạn tải về
IDIOMS_PATH = DATA_DIR / "idioms_proverbs.json"
OUT_PATH = DATA_DIR / "word_freq.json"


def normalize_text(text: str) -> str:
    return unicodedata.normalize("NFC", " ".join(text.strip().lower().split()))


def build_word_freq():
    word_freq: dict[str, int] = {}

    # 1. Giữ lại dữ liệu cũ nếu có
    if OUT_PATH.exists():
        with OUT_PATH.open("r", encoding="utf-8") as f:
            old_data = json.load(f)
            for k, v in old_data.items():
                nk = normalize_text(k)
                if nk:
                    word_freq[nk] = max(word_freq.get(nk, 0), int(v))

    # 2. Đọc bộ từ điển lớn có giấy phép mở (.txt)
    if not RAW_TXT.exists():
        print(f"[LỖI] Không tìm thấy file {RAW_TXT}. Hãy tải file từ điển .txt đặt vào thư mục data/ trước.")
        return

    with RAW_TXT.open("r", encoding="utf-8") as f:
        for line in f:
            w = normalize_text(line)
            if not w:
                continue
            # Nếu file có dạng "từ tần_suất" thì tách ra, không thì mặc định freq = 10
            parts = w.rsplit(maxsplit=1)
            if len(parts) == 2 and parts[1].isdigit():
                word, freq = normalize_text(parts[0]), int(parts[1])
            else:
                word, freq = w, 10

            # Gộp và cộng tần suất
            word_freq[word] = word_freq.get(word, 0) + freq

    # 3. Gộp thêm các câu/từ từ idioms_proverbs.json để đồng bộ
    if IDIOMS_PATH.exists():
        with IDIOMS_PATH.open("r", encoding="utf-8") as f:
            idioms = json.load(f)
            for item in idioms:
                text = normalize_text(item.get("text", ""))
                freq = int(item.get("freq", 500))
                if text:
                    word_freq[text] = max(word_freq.get(text, 0), freq)

    # 4. Sắp xếp giảm dần theo tần suất
    sorted_freq = dict(sorted(word_freq.items(), key=lambda x: (-x[1], x[0])))

    with OUT_PATH.open("w", encoding="utf-8") as f:
        json.dump(sorted_freq, f, ensure_ascii=False, indent=2)

    total = len(sorted_freq)
    print(f"Hoàn tất! Đã lưu {total:,} từ/cụm từ vào {OUT_PATH}")
    if total >= 30000:
        print("[ĐẠT N1] Bộ dữ liệu đã vượt mốc tối thiểu 30.000 từ và cụm từ!")
    else:
        print(f"[CHƯA ĐẠT N1] Còn thiếu {30000 - total:,} từ nữa.")


if __name__ == "__main__":
    build_word_freq()