class VietnameseSyllableDFA:
    """Ô-tô-mát hữu hạn xác định (DFA) kiểm tra cấu trúc âm tiết tiếng Việt hợp lệ."""

    accepting_states = {"q2", "q3"}

    def __init__(self):
        self.initial_consonants = {
            "", "b", "c", "ch", "d", "đ", "g", "gh", "gi", "h", "k", "kh",
            "l", "m", "n", "ng", "ngh", "nh", "p", "ph", "qu", "r", "s",
            "t", "th", "tr", "v", "x"
        }
        self.vowels = set(
            "aăâeêioôơuưy"
            "àằầèềìòồờùừỳ"
            "áắấéếíóốớúứý"
            "ảẳẩẻểỉỏổởủửỷ"
            "ãẵẫẽễĩõỗỡũữỹ"
            "ạặậẹệịọộợụựỵ"
        )
        self.final_consonants = {"", "c", "ch", "m", "n", "ng", "nh", "p", "t"}

    def accepts(self, word: str) -> bool:
        import unicodedata

        word = unicodedata.normalize("NFC", word).lower().strip()
        if not word:
            return False
        if not word.isalpha():
            return False
        base_tone_chars = {}
        from .vietnamese_ime import TONE_TABLE
        for base, variants in TONE_TABLE.items():
            for variant in variants:
                base_tone_chars[variant] = base
        word = "".join(base_tone_chars.get(char, char) for char in word)

        nuclei = {
            "a", "ă", "â", "e", "ê", "i", "o", "ô", "ơ", "u", "ư", "y",
            "ai", "ao", "au", "âu", "ây", "ay", "eo", "eu", "êu", "ia", "iu", "oa", "oe", "oi",
            "ôi", "ơi", "ua", "uă", "uâ", "uê", "ui", "uô", "ưi", "ưa", "ưa",
            "ưu", "uy", "uya", "uyê", "yê",
            "iê", "uơ", "ươ",
            "oai", "oay", "oeo", "uây", "uôi", "uơi", "ươi", "ươu",
            "iêu", "yêu", "uyu",
        }
        final_consonants = sorted(self.final_consonants - {""}, key=len, reverse=True)

        for onset_len in range(min(len(word), 3), -1, -1):
            state = "q0"
            onset = word[:onset_len]
            if onset not in self.initial_consonants:
                continue
            if onset:
                state = "q1"
            if onset in {"k", "gh", "ngh"}:
                remainder = word[onset_len:]
                allowed_vowels = ("e", "ê", "i", "y") if onset == "k" else ("e", "ê", "i")
                if remainder and not remainder.startswith(allowed_vowels):
                    continue
            if onset == "qu":
                remainder = word[onset_len:]
                if remainder and not remainder.startswith(("a", "ă", "â", "e", "ê", "i", "o", "ô", "u", "y")):
                    continue

            remainder = word[onset_len:]
            if not remainder:
                continue

            possible_finals = [""] + final_consonants
            for final in possible_finals:
                if final and not remainder.endswith(final):
                    continue
                nucleus = remainder[:-len(final)] if final else remainder
                nucleus = "".join(base_tone_chars.get(char, char) for char in nucleus)
                if nucleus not in nuclei:
                    continue

                state = "q2"
                if final:
                    state = "q3"
                if state in self.accepting_states:
                    return True
        return False

