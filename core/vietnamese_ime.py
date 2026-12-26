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

TELEX_TONES = {"z": 0, "f": 1, "s": 2, "r": 1, "x": 4, "j": 5}
VNI_TONES = {"0": 0, "2": 1, "1": 2, "3": 3, "4": 4, "5": 5}

def normalize_unicode(text: str, form: str = "NFC") -> str:
    """Chuẩn hóa chuỗi tiếng Việt về dạng NFC (dựng sẵn) hoặc NFD (tổ hợp)."""
    return unicodedata.normalize(form, text)

def _apply_tone(word: str, tone_idx: int) -> str:
    """Gắn dấu thanh vào nguyên âm chính trong từ."""
    chars = list(normalize_unicode(word, "NFD"))
    base_tone_chars = {}
    for base, variants in TONE_TABLE.items():
        for variant in variants:
            base_tone_chars[variant] = base

    for i, char in enumerate(chars):
        base = base_tone_chars.get(char.lower())
        if base:
            upper = char.isupper()
            chars[i] = (TONE_TABLE[base][0].upper() if upper else TONE_TABLE[base][0])

    word = normalize_unicode("".join(chars), "NFC")
    chars = list(word)
    vowel_indices = [i for i, c in enumerate(chars) if c.lower() in TONE_TABLE]
    if not vowel_indices:
        return word

    vowel_text = "".join(chars[i].lower() for i in vowel_indices)
    target_idx = vowel_indices[-1]

    for nucleus in ("ươ", "iê", "yê", "uô", "ua", "uơ"):
        nucleus_indices = []
        for idx in range(len(chars)):
            if idx + len(nucleus) <= len(chars):
                candidate = "".join(chars[idx:idx + len(nucleus)]).lower()
                if candidate == nucleus:
                    nucleus_indices = list(range(idx, idx + len(nucleus)))
                    break
        if nucleus_indices:
            target_idx = nucleus_indices[-1]
            break
    else:
        for nucleus in ("oi", "ai", "ao", "au", "ay", "ui", "eo"):
            if nucleus in vowel_text:
                start = vowel_text.find(nucleus)
                target_idx = vowel_indices[start]
                break
        else:
            for idx in vowel_indices:
                if chars[idx].lower() in "ăâêôơư":
                    target_idx = idx
                    if chars[idx].lower() in "êôơ":
                        break

    base_char = chars[target_idx].lower()
    if base_char == "o" and "oi" in vowel_text and tone_idx == 1:
        base_char = "ơ"
    toned_char = TONE_TABLE[base_char][tone_idx]
    chars[target_idx] = toned_char.upper() if chars[target_idx].isupper() else toned_char
    return "".join(chars)

def process_telex(raw: str) -> str:
    """Chuyển đổi chuỗi gõ kiểu Telex sang tiếng Việt chuẩn NFC."""
    mark_map = {
        "aa": "â", "aw": "ă", "ee": "ê", "oo": "ô", "ow": "ơ", "uw": "ư", "dd": "đ",
    }
    words = raw.split(" ")
    processed_words = []
    for w in words:
        text = w
        replacements = list(mark_map.items()) + [(k.upper(), v.upper()) for k, v in mark_map.items()]
        changed = True
        while changed:
            changed = False
            for k, v in replacements:
                if k in text:
                    text = text.replace(k, v)
                    changed = True

        if w and w[-1].lower() in TELEX_TONES:
            tone = TELEX_TONES[w[-1].lower()]
            text = text[:-1]
            text = _apply_tone(text, tone)
        processed_words.append(text)

    return normalize_unicode(" ".join(processed_words), "NFC")

def process_vni(raw: str) -> str:
    """Chuyển đổi chuỗi gõ kiểu VNI sang tiếng Việt chuẩn NFC."""
    mark_map = {
        "a6": "â", "a8": "ă", "e6": "ê", "o6": "ô", "o7": "ơ", "u7": "ư", "d9": "đ",
    }
    words = raw.split(" ")
    processed_words = []
    for w in words:
        text = w
        replacements = list(mark_map.items()) + [(k.upper(), v.upper()) for k, v in mark_map.items()]
        for k, v in replacements:
            text = text.replace(k, v)

        if w and w[-1] in VNI_TONES:
            tone = VNI_TONES[w[-1]]
            text = text[:-1]
            text = _apply_tone(text, tone)
        processed_words.append(text)

    return normalize_unicode(" ".join(processed_words), "NFC")
