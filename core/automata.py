class VietnameseSyllableDFA:
    """Ô-tô-mát hữu hạn xác định (DFA) kiểm tra cấu trúc âm tiết tiếng Việt hợp lệ."""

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
        word = word.lower().strip()
        if not word:
            return False

        state = "q0"
        initial_part = ""
        final_part = ""

        for ch in word:
            if state == "q0":
                if ch in self.vowels:
                    state = "q2"
                elif ch.isalpha():
                    initial_part += ch
                    state = "q1"
                else:
                    return False

            elif state == "q1":
                if ch in self.vowels:
                    if initial_part not in self.initial_consonants:
                        return False
                    state = "q2"
                elif ch.isalpha():
                    initial_part += ch
                else:
                    return False

            elif state == "q2":
                if ch in self.vowels:
                    state = "q2"
                elif ch.isalpha():
                    final_part += ch
                    state = "q3"
                else:
                    return False

            elif state == "q3":
                if ch.isalpha() and ch not in self.vowels:
                    final_part += ch
                else:
                    return False

        if state == "q2":
            return True
        if state == "q3":
            return final_part in self.final_consonants
        return False

