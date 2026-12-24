import unicodedata

TONE_TABLE = {
    "a": ["a", "à", "á", "ả", "ã", "ạ"],
    "ă": ["ă", "ằ", "ắ", "ẳ", "ẵ", "ặ"],
    "â": ["â", "ầ", "ấ", "ẩ", "ẫ", "ậ"],
    "e": ["e", "è", "é", "ẻ", "ẽ", "ẹ"],
    "ê": ["ê", "ề", "ế", "ể", "ễ", "ệ"],
    "i": ["i", "ì", "í", "ỉ", "ĩ", "ị"],
    "o": ["o", "ò", "ó", "ỏ", "õ", "ọ"],
    "ô": ["ô", "ồ", "ố", "ổ", "ỗ", "ộ"],
    "ơ": ["ơ", "ờ", "ớ", "ở", "ỡ", "ợ"],
    "u": ["u", "ù", "ú", "ủ", "ũ", "ụ"],
    "ư": ["ư", "ừ", "ứ", "ử", "ữ", "ự"],
    "y": ["y", "ỳ", "ý", "ỷ", "ỹ", "ỵ"],
}

TELEX_TONES = {"z": 0, "f": 1, "s": 2, "r": 3, "x": 4, "j": 5}
VNI_TONES = {"0": 0, "2": 1, "1": 2, "3": 3, "4": 4, "5": 5}

def normalize_unicode(text: str, form: str = "NFC") -> str:
    """Chuẩn hóa chuỗi tiếng Việt về dạng NFC (dựng sẵn) hoặc NFD (tổ hợp)."""
    return unicodedata.normalize(form, text)

def _apply_tone(word: str, tone_idx: int) -> str:
    """Gắn dấu thanh vào nguyên âm chính trong từ."""
    chars = list(word)
    vowel_indices = [i for i, c in enumerate(chars) if c.lower() in TONE_TABLE]
    if not vowel_indices:
        return word

    target_idx = vowel_indices[-1]
    for idx in vowel_indices:
        if chars[idx].lower() in "ăâêôơư":
            target_idx = idx
            break

    base_char = chars[target_idx].lower()
    toned_char = TONE_TABLE[base_char][tone_idx]
    chars[target_idx] = toned_char.upper() if chars[target_idx].isupper() else toned_char
    return "".join(chars)

def process_telex(raw: str) -> str:
    """Chuyển đổi chuỗi gõ kiểu Telex sang tiếng Việt chuẩn NFC."""
    hat_map = {
        "aa": "â", "aw": "ă", "ee": "ê", "oo": "ô", "ow": "ơ", "uw": "ư", "dd": "đ",
        "AA": "Â", "AW": "Ă", "EE": "Ê", "OO": "Ô", "OW": "Ơ", "UW": "Ư", "DD": "Đ",
    }
    text = raw
    for k, v in hat_map.items():
        text = text.replace(k, v)

    words = text.split(" ")
    processed_words = []
    for w in words:
        if w and w[-1].lower() in TELEX_TONES:
            tone = TELEX_TONES[w[-1].lower()]
            w = _apply_tone(w[:-1], tone)
        processed_words.append(w)

    return normalize_unicode(" ".join(processed_words), "NFC")

def process_vni(raw: str) -> str:
    """Chuyển đổi chuỗi gõ kiểu VNI sang tiếng Việt chuẩn NFC."""
    hat_map = {
        "a6": "â", "a8": "ă", "e6": "ê", "o6": "ô", "o7": "ơ", "u7": "ư", "d9": "đ",
        "A6": "Â", "A8": "Ă", "E6": "Ê", "O6": "Ô", "O7": "Ơ", "U7": "Ư", "D9": "Đ",
    }
    text = raw
    for k, v in hat_map.items():
        text = text.replace(k, v)

    words = text.split(" ")
    processed_words = []
    for w in words:
        if w and w[-1] in VNI_TONES:
            tone = VNI_TONES[w[-1]]
            w = _apply_tone(w[:-1], tone)
        processed_words.append(w)

    return normalize_unicode(" ".join(processed_words), "NFC")
