from collections.abc import Callable
import re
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
_TONE_INFO = {
    char: (base, tone_idx)
    for base, variants in TONE_TABLE.items()
    for tone_idx, char in enumerate(variants)
}
_BASE_TONES = {base: variants for base, variants in TONE_TABLE.items()}

def normalize_unicode(text: str, form: str = "NFC") -> str:
    """Chuẩn hóa chuỗi tiếng Việt về dạng NFC (dựng sẵn) hoặc NFD (tổ hợp)."""
    return unicodedata.normalize(form, text)


def _tone_info(char: str) -> int | None:
    info = _TONE_INFO.get(char.lower())
    return info[1] if info else None


def _vowel_base(char: str) -> str:
    info = _TONE_INFO.get(char.lower())
    return info[0] if info else char


def _tone_target_index(word: str, start_index: int | None = None) -> int:
    if start_index is None:
        starts_with_digraph_onset = word.lower().startswith("qu") or (
            word.lower().startswith("gi")
            and len(word) > 2
            and _vowel_base(word[2]) in TONE_TABLE
        )
        start_index = 2 if starts_with_digraph_onset else 0
    vowel_indices = [
        index for index, char in enumerate(word)
        if index >= start_index and _vowel_base(char) in TONE_TABLE
    ]
    if not vowel_indices:
        return -1

    cluster = [vowel_indices[-1]]
    for index in reversed(vowel_indices[:-1]):
        if index != cluster[0] - 1:
            break
        cluster.insert(0, index)

    if len(cluster) == 1:
        return cluster[0]
    if len(cluster) == 2:
        if "".join(_vowel_base(word[index]).lower() for index in cluster) in {"uê", "uơ"}:
            return cluster[1]
        return cluster[1] if cluster[-1] < len(word) - 1 else cluster[0]
    if "".join(_vowel_base(word[index]).lower() for index in cluster) == "uyê":
        return cluster[-1]
    return cluster[len(cluster) // 2]


def _apply_tone(word: str, tone_idx: int) -> str:
    """Gắn dấu thanh vào nguyên âm chính trong từ."""
    word = normalize_unicode(word, "NFC")
    chars = [
        _vowel_base(char).upper() if char.isupper() else _vowel_base(char)
        for char in word
    ]
    target_idx = _tone_target_index("".join(chars))
    if target_idx < 0:
        return word

    base_char = chars[target_idx].lower()
    toned_char = _BASE_TONES[base_char][tone_idx]
    chars[target_idx] = toned_char.upper() if chars[target_idx].isupper() else toned_char
    return normalize_unicode("".join(chars), "NFC")


def _replace_pairs(text: str, mapping: dict[str, str]) -> str:
    result = []
    index = 0
    while index < len(text):
        pair = text[index:index + 2].lower()
        replacement = mapping.get(pair)
        if replacement is None:
            result.append(text[index])
            index += 1
            continue
        result.append(replacement.upper() if text[index].isupper() else replacement)
        index += 2
    return "".join(result)


def _process_chunks(raw: str, process_word: Callable[[str], str]) -> str:
    chunks = re.split(r"([^\w]+)", raw)
    return "".join(
        process_word(chunk) if any(char.isalpha() for char in chunk) else chunk
        for chunk in chunks
    )


def process_telex(raw: str) -> str:
    """Chuyển đổi chuỗi gõ kiểu Telex sang tiếng Việt chuẩn NFC."""
    mark_map = {
        "aa": "â", "aw": "ă", "ee": "ê", "oo": "ô", "ow": "ơ", "uw": "ư", "dd": "đ",
    }

    def process_word(word: str) -> str:
        text = _replace_pairs(word, mark_map)
        tone = TELEX_TONES.get(word[-1].lower()) if word else None
        if tone is not None and any(_vowel_base(char) in TONE_TABLE for char in text[:-1]):
            text = _apply_tone(text[:-1], tone)
        return text

    return normalize_unicode(_process_chunks(raw, process_word), "NFC")

def process_vni(raw: str) -> str:
    """Chuyển đổi chuỗi gõ kiểu VNI sang tiếng Việt chuẩn NFC."""
    mark_map = {
        "a6": "â", "a8": "ă", "e6": "ê", "o6": "ô", "o7": "ơ", "u7": "ư", "d9": "đ",
    }

    def process_word(word: str) -> str:
        text = _replace_pairs(word, mark_map)
        tone = VNI_TONES.get(word[-1]) if word else None
        previous_pair = word[-3:-1].lower()
        has_numeric_prefix = (
            len(word) > 1
            and word[-2].isdigit()
            and previous_pair not in mark_map
        )
        if (
            tone is not None
            and not has_numeric_prefix
            and any(_vowel_base(char) in TONE_TABLE for char in text[:-1])
        ):
            text = _apply_tone(text[:-1], tone)
        return text

    return normalize_unicode(_process_chunks(raw, process_word), "NFC")
