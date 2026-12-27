import unicodedata

from .vietnamese_ime import TONE_TABLE, _tone_info, _tone_target_index, _vowel_base


RIMES_BY_FINAL = {
    "": {
        "a", "e", "ê", "i", "o", "ô", "ơ", "u", "ư", "y",
        "ai", "ao", "au", "âu", "ay", "ây", "eo", "êu", "ia", "iu", "iêu",
        "oa", "oe", "oai", "oao", "oay", "oeo", "oi", "ôi", "ơi", "ua", "uê",
        "ui", "uôi", "uơ", "uây", "uy", "uya", "uyu", "ưa", "ưu", "ươi",
        "ươu", "yêu",
    },
    "c": {
        "ac", "ăc", "âc", "ec", "êc", "ic", "oc", "ôc", "ơc", "uc", "ưc",
        "iêc", "uôc", "ươc", "oac", "oăc", "ooc",
    },
    "ch": {"ach", "êch", "ich", "oach", "uêch", "uych"},
    "m": {
        "am", "ăm", "âm", "em", "êm", "im", "om", "ôm", "ơm", "um", "ưm",
        "iêm", "yêm", "uôm", "ươm", "oăm", "oam", "oem",
    },
    "n": {
        "an", "ăn", "ân", "en", "ên", "in", "on", "ôn", "ơn", "un", "ưn",
        "yn", "iên", "yên", "uân", "uên", "uôn", "uyên", "ươn", "oan", "oăn", "oen",
    },
    "ng": {
        "ang", "ăng", "âng", "eng", "êng", "ing", "ong", "ông", "ơng",
        "ung", "ưng", "iêng", "yêng", "uông", "ương", "oang", "oăng", "oong", "uâng",
    },
    "nh": {"anh", "ênh", "inh", "oanh", "uênh", "uynh", "ynh"},
    "p": {
        "ap", "ăp", "âp", "ep", "êp", "ip", "op", "ôp", "ơp", "up", "ưp",
        "iêp", "uôp", "ươp", "oap", "oăp",
    },
    "t": {
        "at", "ăt", "ât", "et", "êt", "it", "ot", "ôt", "ơt", "ut", "ưt",
        "iêt", "yêt", "uôt", "ươt", "oat", "oăt", "oet", "uât", "uyêt", "yt", "uyt",
    },
}


class VietnameseSyllableDFA:
    """Ô-tô-mát hữu hạn xác định (DFA) kiểm tra cấu trúc âm tiết tiếng Việt hợp lệ."""

    accepting_states = {"q2", "q3"}

    def __init__(self):
        self.initial_consonants = {
            "", "b", "c", "ch", "d", "đ", "g", "gh", "gi", "h", "k", "kh",
            "l", "m", "n", "ng", "ngh", "nh", "p", "ph", "qu", "r", "s",
            "t", "th", "tr", "v", "x",
        }
        self.vowels = {
            char for variants in TONE_TABLE.values() for char in variants
        }
        self.final_consonants = set(RIMES_BY_FINAL) - {""}

    @staticmethod
    def _transition(state: str, symbol: str) -> str:
        if state == "q_err":
            return state
        transitions = {
            ("q0", "onset"): "q1",
            ("q0", "vowel"): "q2",
            ("q1", "vowel"): "q2",
            ("q2", "vowel"): "q2",
            ("q2", "coda"): "q3",
        }
        return transitions.get((state, symbol), "q_err")

    @staticmethod
    def _onset_matches_rime(onset: str, rime: str) -> bool:
        if not rime:
            return False
        first_vowel = rime[0]
        if onset in {"c", "g"}:
            return first_vowel not in "eêiy" or (onset == "g" and rime == "i")
        if onset == "k":
            return first_vowel in "eêiy"
        if onset in {"gh", "ngh"}:
            return first_vowel in "eêi"
        if onset == "ng":
            return first_vowel not in "eêiy"
        if onset == "qu":
            return first_vowel in "aăâeêioôơuưy"
        return True

    def accepts(self, word: str) -> bool:
        word = unicodedata.normalize("NFC", word).lower().strip()
        if not word or not word.isalpha():
            return False

        tone_marks = [
            (index, tone)
            for index, char in enumerate(word)
            if (tone := _tone_info(char)) is not None and tone != 0
        ]
        if len(tone_marks) > 1:
            return False

        normalized = "".join(_vowel_base(char) for char in word)
        onset_candidates = sorted(
            (onset for onset in self.initial_consonants if onset),
            key=len,
            reverse=True,
        )
        onset_candidates.append("")

        for onset in onset_candidates:
            if onset and not normalized.startswith(onset):
                continue
            remainder = normalized[len(onset):]
            if not remainder or not self._onset_matches_rime(onset, remainder):
                continue

            for final, rimes in RIMES_BY_FINAL.items():
                if not remainder.endswith(final):
                    continue
                if remainder not in rimes:
                    continue

                nucleus = remainder[:-len(final)] if final else remainder
                if not nucleus:
                    continue
                state = "q0"
                if onset:
                    state = self._transition(state, "onset")
                for _ in nucleus:
                    state = self._transition(state, "vowel")
                if final:
                    state = self._transition(state, "coda")
                if state not in self.accepting_states:
                    continue

                if final in {"c", "ch", "p", "t"}:
                    if not tone_marks or tone_marks[0][1] not in {2, 5}:
                        continue
                if tone_marks:
                    target_index = _tone_target_index(word, len(onset))
                    alternate_open_diphthong = (
                        not final
                        and remainder in {"oa", "oe", "uy"}
                        and tone_marks[0][0] in range(len(onset), len(onset) + len(remainder))
                    )
                    if tone_marks[0][0] != target_index and not alternate_open_diphthong:
                        continue
                return True
        return False
