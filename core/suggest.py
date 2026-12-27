"""Đề xuất sửa lỗi chính tả: BK-Tree (tìm từ gần) + tần suất (xếp hạng).

Dữ liệu đầu vào là dict {cụm từ: tần suất}, đúng định dạng của
data/word_freq.json do phần "Dữ liệu và gợi ý từ" tạo ra (engine.word_freq).
Vì khóa của dict có thể là cụm nhiều âm tiết ("có công mài sắt"), ta tách
thành từng âm tiết và cộng dồn tần suất. Mỗi âm tiết hợp lệ là một nút của
BK-Tree. Sửa lỗi được thực hiện trên từng âm tiết.

Xếp hạng gợi ý: khoảng cách Levenshtein nhỏ hơn thì đứng trước; bằng nhau
thì từ có tần suất cao hơn đứng trước; vẫn bằng nhau thì theo chữ cái.
"""
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path

from core.bktree import BKTree


def clean(text: str) -> str:
    """Chuẩn hóa giống normalize_text của word_suggestion: thường, gọn khoảng trắng, NFC."""
    return unicodedata.normalize("NFC", " ".join(text.strip().lower().split()))

WORD_RE = re.compile(r"(?:[^\W\d_]|[\u0300-\u036f])+")

def match_case(original: str, suggestion: str) -> str:
    """Giữ kiểu chữ người dùng gõ: HỌC / Học / học."""
    if len(original) > 1 and original.isupper():
        return suggestion.upper()
    if original[:1].isupper():
        return suggestion[:1].upper() + suggestion[1:]
    return suggestion

def default_tolerance(syllable: str) -> int:
    """Âm tiết ngắn thì chỉ cho sai 1 ký tự, nếu không sẽ khớp quá nhiều từ."""
    return 1 if len(syllable) <= 3 else 2


class SpellChecker:
    def __init__(self, word_freq: dict[str, int]):
        self.syllable_freq: Counter = Counter()
        for phrase, freq in word_freq.items():
            for syllable in clean(phrase).split():
                self.syllable_freq[syllable] += freq
        self.tree = BKTree()
        self.tree.extend(self.syllable_freq)

    @classmethod
    def from_json(cls, path) -> "SpellChecker":
        with Path(path).open("r", encoding="utf-8") as f:
            return cls(json.load(f))

    def __len__(self) -> int:
        return len(self.syllable_freq)

    def is_correct(self, syllable: str) -> bool:
        return clean(syllable) in self.syllable_freq

    def suggest(self, syllable: str, k: int = 3, max_dist: int | None = None) -> list[dict]:
        """Trả về tối đa k gợi ý cho MỘT âm tiết, dạng
        [{"word": ..., "dist": ..., "freq": ...}, ...].
        Nếu âm tiết đã đúng thì trả về chính nó (dist = 0)."""
        s = clean(syllable)
        if not s or " " in s:
            return []
        if s in self.syllable_freq:
            return [{"word": s, "dist": 0, "freq": self.syllable_freq[s]}]

        tol = default_tolerance(s) if max_dist is None else max_dist
        found = self.tree.search(s, tol)
        found.sort(key=lambda t: (t[0], -self.syllable_freq[t[1]], t[1]))
        return [{"word": w, "dist": d, "freq": self.syllable_freq[w]}
                for d, w in found[:k]]

    def check_text(self, text: str, k: int = 3) -> list[dict]:
        errors = []
        for index, m in enumerate(WORD_RE.finditer(text)):
            original = m.group()
            syllable = clean(original)
            if syllable in self.syllable_freq:
                continue
            options = self.suggest(syllable, k=k)
            errors.append({
                "index": index,
                "word": syllable,
                "original": original,
                "start": m.start(),
                "end": m.end(),
                "suggestions": [match_case(original, o["word"]) for o in options],
            })
        return errors
            