import json
import re
import unicodedata
from collections import Counter
from pathlib import Path

from core.automata import VietnameseSyllableDFA
from core.bktree import BKTree
from core.parallel_edit import EditIndex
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
        self.dfa = VietnameseSyllableDFA()
        self.tree = BKTree()
        self.tree.extend(self.syllable_freq)
        # Chỉ lập chỉ mục cho âm tiết ngắn. Giữ BK-Tree để đối chứng và dự phòng.
        self.index = (EditIndex(self.syllable_freq)
                      if max(map(len, self.syllable_freq), default=0) <= 32 else None)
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

    def suggest(self, syllable: str, k: int = 3, max_dist: int | None = None,
                *, check_structure: bool = False) -> list[dict]:
        s = clean(syllable)
        if not s or " " in s:
            return []
        if not check_structure and s in self.syllable_freq:
            return [{"word": s, "dist": 0, "freq": self.syllable_freq[s]}]

        tol = default_tolerance(s) if max_dist is None else max_dist
        if self.index is not None and tol in (0, 1, 2) and len(self.tree) == len(self.index.words):
            self.tree.last_visited = 0
            found = self.index.search(s, tol)
        else:
            found = self.tree.search(s, tol)
        found.sort(key=lambda t: (t[0], -self.syllable_freq[t[1]], t[1]))

        # Âm tiết giải mã được từ phím Telex/VNI luôn đứng trước các gợi ý theo khoảng cách.
        results = []
        if self.use_ime:
            for w in self.ime_candidates(s):
                if check_structure and not self._valid_structure(w):
                    continue
                results.append({"word": w, "dist": levenshtein_fast(s, w),
                                "freq": self.syllable_freq[w], "source": "ime"})
        seen = {r["word"] for r in results}
        for d, w in found:
            if 0 <= k <= len(results):
                break
            if check_structure and (not d or not self._valid_structure(w)):
                continue
            if w not in seen:
                results.append({"word": w, "dist": d, "freq": self.syllable_freq[w],
                                "source": "edit"})
        return results[:k]

    def _valid_structure(self, word: str) -> bool:
        # DFA hiện thiếu một số vần. Chỉ áp dụng ngoại lệ cho mục đã có từ điển.
        if self.dfa.accepts(word):
            return True
        if word not in self.syllable_freq or not word.isalpha():
            return False
        if word in {"gửi", "ngửi", "chửi", "cửi", "gìn", "gíp", "tuýp"}:
            return True
        # Từ mượn viết liền như video, ôtô có nhiều cụm nguyên âm.
        groups = 0
        previous = False
        for char in word:
            vowel = char in self.dfa.vowels
            if vowel and not previous:
                groups += 1
            previous = vowel
        return groups > 1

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
                if not syllable.isalpha():
                    continue
                check_ime = self.use_ime and "oo" in syllable and syllable not in self.phrases
                if not check_ime and (self._valid_structure(syllable) or original.isupper()):
                    continue

                # Giữ các thành tố trong cụm đã biết, ví dụ Chiềng Khoong, ka beo.
                if pos and clean(text[tokens[pos - 1].start():m.end()]) in self.phrases:
                    continue
                if pos + 1 < len(tokens) and clean(text[m.start():tokens[pos + 1].end()]) in self.phrases:
                    continue

                if check_ime:
                    words = self.ime_candidates(syllable)[:k]
                    if not words and self._valid_structure(syllable):
                        continue
                else:
                    words = []
                if not words:
                    words = [o["word"] for o in self.suggest(syllable, k=k, check_structure=True)]
                suggestions = [match_case(original, w) for w in words]

            elif any(ch.isdigit() for ch in syllable):
                # Có chữ số: chỉ coi là gõ VNI nếu giải mã ra âm tiết có trong từ điển.
                words = self.ime_candidates(syllable)[:k] if self.use_ime else []
                if not words:
                    continue  # mã, số hiệu như "mp3", "A12"
                suggestions = [match_case(original, w) for w in words]
            else:
                options = self.suggest(syllable, k=k, check_structure=True)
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
