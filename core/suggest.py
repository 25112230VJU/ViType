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
from core.error_gen import to_telex
from core.levenshtein import levenshtein_fast
from core.vietnamese_ime import process_telex, process_vni


def clean(text: str) -> str:
    return unicodedata.normalize("NFC", " ".join(text.strip().lower().split()))


# Một "từ" = chuỗi chữ cái (kể cả chữ có dấu). Dải U+0300–U+036F là các dấu rời của
# Unicode NFD, nên văn bản gõ ở dạng NFD cũng được tách đúng.
WORD_RE = re.compile(r"(?:[^\W\d_]|[\u0300-\u036f])+")


def match_case(original: str, suggestion: str) -> str:
    """Giữ kiểu chữ người dùng gõ: HỌC / Học / học."""
    if len(original) > 1 and original.isupper():
        return suggestion.upper()
    if original[:1].isupper():
        return suggestion[:1].upper() + suggestion[1:]
    return suggestion


def default_tolerance(syllable: str) -> int:
    return 1 if len(syllable) <= 3 else 2


class SpellChecker:
    def __init__(self, word_freq: dict[str, int]):
        self.syllable_freq: Counter = Counter()
        for phrase, freq in word_freq.items():
            for syllable in clean(phrase).split():
                self.syllable_freq[syllable] += freq
        self.tree = BKTree()
        self.tree.extend(self.syllable_freq)
        self.use_ime = True   # False: chỉ dùng khoảng cách chỉnh sửa (để so sánh trước/sau)

    @classmethod
    def from_json(cls, path) -> "SpellChecker":
        with Path(path).open("r", encoding="utf-8") as f:
            return cls(json.load(f))

    def __len__(self) -> int:
        return len(self.syllable_freq)

    def is_correct(self, syllable: str) -> bool:
        return clean(syllable) in self.syllable_freq

    def ime_candidates(self, s: str) -> list[str]:
        """Giải mã s như chuỗi phím Telex/VNI; chỉ giữ kết quả là âm tiết có trong từ điển.

        Thử 3 cách: Telex trên chuỗi gốc; Telex sau khi đổi các chữ đã có dấu về phím
        (để xử lý "hiêur" gõ dở: ê đã thành, dấu hỏi r còn là phím); VNI trên chuỗi gốc.
        Xếp theo tần suất giảm dần.
        """
        attempts = [(process_telex, s), (process_telex, to_telex(s)), (process_vni, s)]
        found: list[str] = []
        for decode, text in attempts:
            try:
                out = clean(decode(text))
            except Exception:
                continue
            if out != s and out in self.syllable_freq and out not in found:
                found.append(out)
        found.sort(key=lambda w: (-self.syllable_freq[w], w))
        return found

    def suggest(self, syllable: str, k: int = 3, max_dist: int | None = None) -> list[dict]:
        s = clean(syllable)
        if not s or " " in s:
            return []
        if s in self.syllable_freq:
            return [{"word": s, "dist": 0, "freq": self.syllable_freq[s]}]

        tol = default_tolerance(s) if max_dist is None else max_dist
        found = self.tree.search(s, tol)
        found.sort(key=lambda t: (t[0], -self.syllable_freq[t[1]], t[1]))

        # Âm tiết giải mã được từ phím Telex/VNI luôn đứng trước các gợi ý theo khoảng cách.
        results = []
        if self.use_ime:
            for w in self.ime_candidates(s):
                results.append({"word": w, "dist": levenshtein_fast(s, w),
                                "freq": self.syllable_freq[w], "source": "ime"})
        seen = {r["word"] for r in results}
        for d, w in found:
            if w not in seen:
                results.append({"word": w, "dist": d, "freq": self.syllable_freq[w],
                                "source": "edit"})
        return results[:k]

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