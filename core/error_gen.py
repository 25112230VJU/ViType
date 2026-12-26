"""Sinh bộ lỗi chính tả thử nghiệm CÓ KIỂM SOÁT cho tiếng Việt.

Mỗi dòng: (sai, đúng, loại_lỗi, khoảng_cách_Levenshtein).
  - Lấy mẫu từ tập âm tiết ĐÚNG của từ điển.
  - Với mỗi loại lỗi, áp dụng đúng một biến đổi lên âm tiết.
  - Cố định seed nên chạy lại cho ra cùng một bộ dữ liệu.
  - Loại bỏ mọi dạng sai mà tự nó là âm tiết hợp lệ (lỗi "từ có nghĩa khác"),
    vì bộ kiểm tra chính tả không thể coi đó là lỗi.

Các loại lỗi:
  Gõ phím:  delete, insert, substitute_key, transpose
  Dấu:      missing_diacritic, missing_tone, wrong_tone
  Chính tả: initial_confusion (s/x, ch/tr, d/gi/r, n/l),
            final_confusion (n/ng, c/t), spelling_rule (ngh/g/gh/k)
  Bộ gõ:    telex_raw (gõ Telex nhưng bộ gõ chưa bật)
"""
import csv
import random
import unicodedata
from pathlib import Path
from typing import Callable, Iterable

from core.keyboard import KEY_NEIGHBORS, base_letter
from core.levenshtein import levenshtein_fast

TONE_MARKS = {          # dấu thanh (combining) -> tên
    "\u0301": "sắc", "\u0300": "huyền", "\u0309": "hỏi",
    "\u0303": "ngã", "\u0323": "nặng",
}
TONE_KEY = {"\u0301": "s", "\u0300": "f", "\u0309": "r", "\u0303": "x", "\u0323": "j"}
CONFUSABLE_TONE = {     # cặp dấu hay nhầm nhất
    "\u0309": "\u0303", "\u0303": "\u0309",   # hỏi <-> ngã
    "\u0301": "\u0323", "\u0323": "\u0301",   # sắc <-> nặng
}
VOWELS = "aeiouy"


def _nfd(s): return unicodedata.normalize("NFD", s)
def _nfc(s): return unicodedata.normalize("NFC", s)


def get_tone(s: str) -> str | None:
    for ch in _nfd(s):
        if ch in TONE_MARKS:
            return ch
    return None


def remove_tone(s: str) -> str:
    return _nfc("".join(ch for ch in _nfd(s) if ch not in TONE_MARKS))


def set_tone(s: str, new_mark: str) -> str:
    """Đổi dấu thanh. Dấu mũ/móc/trăng luôn đặt TRƯỚC dấu thanh để ghép đúng ký tự
    (nếu không, "ặ" đổi sang sắc sẽ thành "á" + dấu trăng rời)."""
    clusters: list[list[str]] = []
    for ch in _nfd(s):
        if unicodedata.combining(ch) and clusters:
            clusters[-1].append(ch)
        else:
            clusters.append([ch])
    out = []
    for c in clusters:
        if any(m in TONE_MARKS for m in c[1:]):
            c = [c[0]] + [m for m in c[1:] if m not in TONE_MARKS] + [new_mark]
        out.extend(c)
    return _nfc("".join(out))


def strip_diacritics(s: str) -> str:
    out = "".join(ch for ch in _nfd(s) if not unicodedata.combining(ch))
    return out.replace("đ", "d").replace("Đ", "D")


def to_telex(s: str) -> str:
    """Các phím Telex cần bấm để gõ ra âm tiết s (dấu thanh đặt cuối âm tiết)."""
    keys, tone = [], ""
    for ch in s:
        if ch == "đ":
            keys.append("dd")
            continue
        d = _nfd(ch)
        base, marks = d[0], d[1:]
        piece = base
        for m in marks:
            if m == "\u0302":       piece = base + base       # â ê ô
            elif m == "\u0306":     piece = base + "w"        # ă
            elif m == "\u031b":     piece = base + "w"        # ơ ư
            elif m in TONE_KEY:     tone = TONE_KEY[m]
        keys.append(piece)
    return "".join(keys) + tone


# ----------------------------------------------------------------------
# Các hàm sinh lỗi: nhận âm tiết đúng s và rng, trả về dạng sai (hoặc None)
# ----------------------------------------------------------------------
def gen_delete(s, rng):
    if len(s) < 2:
        return None
    i = rng.randrange(len(s))
    return s[:i] + s[i + 1:]


def gen_insert(s, rng):
    i = rng.randrange(len(s))
    near = KEY_NEIGHBORS.get(base_letter(s[i]), [])
    ch = rng.choice(near) if near and rng.random() < 0.5 else s[i]   # phím kề hoặc gõ đúp
    return s[:i] + ch + s[i:]


def gen_substitute_key(s, rng):
    idx = [i for i, ch in enumerate(s) if KEY_NEIGHBORS.get(base_letter(ch))]
    if not idx:
        return None
    i = rng.choice(idx)
    return s[:i] + rng.choice(KEY_NEIGHBORS[base_letter(s[i])]) + s[i + 1:]


def gen_transpose(s, rng):
    idx = [i for i in range(len(s) - 1) if s[i] != s[i + 1]]
    if not idx:
        return None
    i = rng.choice(idx)
    return s[:i] + s[i + 1] + s[i] + s[i + 2:]


def gen_missing_diacritic(s, rng):
    w = strip_diacritics(s)
    return None if w == s else w


def gen_missing_tone(s, rng):
    return remove_tone(s) if get_tone(s) else None


def gen_wrong_tone(s, rng):
    t = get_tone(s)
    if t is None:
        return None
    if t in CONFUSABLE_TONE and rng.random() < 0.7:
        new = CONFUSABLE_TONE[t]
    else:
        new = rng.choice([m for m in TONE_MARKS if m != t])
    return set_tone(s, new)


INITIAL_GROUPS = [["s", "x"], ["ch", "tr"], ["d", "gi", "r"], ["n", "l"]]
INITIAL_ORDER = ["ch", "tr", "gi", "s", "x", "d", "r", "n", "l"]    # dài trước


def gen_initial_confusion(s, rng):
    if s.startswith(("ng", "nh")):
        return None
    for ini in INITIAL_ORDER:
        if s.startswith(ini):
            rest = s[len(ini):]
            if not rest or base_letter(rest[0]) not in VOWELS:
                return None
            group = next(g for g in INITIAL_GROUPS if ini in g)
            return rng.choice([x for x in group if x != ini]) + rest
    return None


def gen_final_confusion(s, rng):
    if s.endswith(("nh", "ch")):
        return None
    if s.endswith("ng"):
        return s[:-2] + "n"
    if s.endswith("n"):
        return s + "g"
    if s.endswith("c"):
        return s[:-1] + "t"
    if s.endswith("t"):
        return s[:-1] + "c"
    return None


def gen_spelling_rule(s, rng):
    if s.startswith("ngh"):
        return "ng" + s[3:]
    if s.startswith("gh"):
        return "g" + s[2:]
    if s.startswith("k") and not s.startswith("kh"):
        return "c" + s[1:]
    return None


def gen_telex_raw(s, rng):
    w = to_telex(s)
    return None if w == s else w


GENERATORS: dict[str, Callable] = {
    "delete": gen_delete,
    "insert": gen_insert,
    "substitute_key": gen_substitute_key,
    "transpose": gen_transpose,
    "missing_diacritic": gen_missing_diacritic,
    "missing_tone": gen_missing_tone,
    "wrong_tone": gen_wrong_tone,
    "initial_confusion": gen_initial_confusion,
    "final_confusion": gen_final_confusion,
    "spelling_rule": gen_spelling_rule,
    "telex_raw": gen_telex_raw,
}


def generate(syllables: Iterable[str], vocabulary: Iterable[str] | None = None,
             per_type: int = 200, seed: int = 42) -> list[dict]:
    """Sinh bộ lỗi. `syllables`: các âm tiết đúng dùng để lấy mẫu.
    `vocabulary`: toàn bộ âm tiết hợp lệ (để loại dạng sai trùng từ có nghĩa)."""
    pool = sorted(set(syllables))
    valid = set(vocabulary) if vocabulary is not None else set(pool)
    rng = random.Random(seed)
    rows, seen = [], set()
    for name, fn in GENERATORS.items():
        order = pool[:]
        rng.shuffle(order)
        made = 0
        for correct in order:
            if made >= per_type:
                break
            wrong = fn(correct, rng)
            if not wrong or wrong == correct or wrong in valid:
                continue
            if (wrong, correct) in seen:
                continue
            seen.add((wrong, correct))
            rows.append({"wrong": wrong, "correct": correct, "error_type": name,
                         "distance": levenshtein_fast(wrong, correct)})
            made += 1
    return rows


FIELDS = ["wrong", "correct", "error_type", "distance"]


def write_csv(rows: list[dict], path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:     # BOM để Excel đọc đúng
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)


def read_csv(path) -> list[dict]:
    with Path(path).open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["distance"] = int(r["distance"])
    return rows


def main() -> None:
    """python -m core.error_gen  ->  tạo data/spelling_errors.csv"""
    from collections import Counter
    from core.suggest import SpellChecker

    data_dir = Path(__file__).resolve().parent.parent / "data"
    sc = SpellChecker.from_json(data_dir / "word_freq.json")
    syllables = [s for s, f in sc.syllable_freq.items() if s.isalpha() and len(s) >= 2]
    rows = generate(syllables, vocabulary=sc.syllable_freq, per_type=200, seed=42)
    out = data_dir / "spelling_errors.csv"
    write_csv(rows, out)
    print(f"Đã ghi {len(rows)} dòng vào {out}")
    for name, n in Counter(r["error_type"] for r in rows).items():
        print(f"  {name:20s} {n}")


if __name__ == "__main__":
    main()