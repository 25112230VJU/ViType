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


WORD_RE = re.compile(r"(?:[^\W_]|[\u0300-\u036f])+")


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
        # Lưu các cụm từ gốc để kiểm tra ngữ cảnh
        self.phrases = {clean(phrase) for phrase in word_freq}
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
                # Xử lý dấu thanh gõ trước phụ âm cuối
        # và trường hợp lặp phím cuối khi gõ Telex
        early = re.fullmatch(r"([a-z]*[aeiouy])([sj])([tcp])\3?", s)

        if early:
            stem, tone, final = early.groups()
            attempts.append((process_telex, stem + final + tone))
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
        """Kiểm tra cả đoạn văn. Dấu câu, chữ số, khoảng trắng bị bỏ qua khi kiểm tra,
        nhưng vị trí luôn tính trên văn bản GỐC để gạch chân / thay thế trên web.

        Với mỗi âm tiết sai trả về:
          index        thứ tự từ trong văn bản (tính từ 0, chỉ đếm từ)
          word         dạng chuẩn hóa (chữ thường, NFC)
          original     đúng như người dùng gõ
          start, end   vị trí trong văn bản gốc: text[start:end] == original
          suggestions  danh sách từ gợi ý, đã khớp hoa/thường với original
        """
        errors = []
        index = -1
        # Lưu danh sách từ và vị trí trong văn bản gốc
        tokens = list(WORD_RE.finditer(text))

        for pos, m in enumerate(tokens):
            original = m.group()
            syllable = clean(original)
            if not any(ch.isalpha() for ch in syllable):
                continue  # chỉ có chữ số, không phải từ
            index += 1
            if syllable in self.syllable_freq:

                # Giữ nguyên từ hợp lệ hoặc từ không chứa "oo"
                if not self.use_ime or "oo" not in syllable or syllable in self.phrases:
                    continue

                # Kiểm tra cụm từ với từ đứng trước
                if pos and clean(text[tokens[pos - 1].start():m.end()]) in self.phrases:
                    continue

                # Kiểm tra cụm từ với từ đứng sau
                if pos + 1 < len(tokens) and clean(text[m.start():tokens[pos + 1].end()]) in self.phrases:
                    continue

                # Thử giải mã Telex nếu không thuộc cụm từ hợp lệ
                words = self.ime_candidates(syllable)[:k]

                if not words:
                    continue

                suggestions = [match_case(original, w) for w in words]

            elif any(ch.isdigit() for ch in syllable):
                # Có chữ số: chỉ coi là gõ VNI nếu giải mã ra âm tiết có trong từ điển.
                words = self.ime_candidates(syllable)[:k] if self.use_ime else []
                if not words:
                    continue  # mã, số hiệu như "mp3", "A12"
                suggestions = [match_case(original, w) for w in words]
            else:
                options = self.suggest(syllable, k=k)
                suggestions = [match_case(original, o["word"]) for o in options]
            errors.append({
                "index": index,
                "word": syllable,
                "original": original,
                "start": m.start(),
                "end": m.end(),
                "suggestions": suggestions,
            })
        return errors