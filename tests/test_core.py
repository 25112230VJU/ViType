import unicodedata
from core.automata import VietnameseSyllableDFA
from core.vietnamese_ime import normalize_unicode, process_telex, process_vni

def test_dfa_valid_syllables():
    dfa = VietnameseSyllableDFA()
    valid_words = [
        "a", "em", "tiếng", "việt", "nghiêng", "khuya", "toán", "trường",
        "nghĩa", "kẻ", "qua", "cây", "cầu", "nếu", "ký", "kỹ", "kỳ", "ngũ",
        "ngoặt", "khoăn", "xoắn", "thoắt", "oằn", "ngoằn", "oẵm",
        "quở", "quơ", "quờ", "xoong", "boong", "soóc",
        "bác", "bạc", "bách", "bạch", "bát", "bạt", "báp", "bạp",
        "hoạt", "khuyên", "khuyến", "quá", "gì", "gia", "cuối", "cười",
        "buổi", "cứu", "hóa", "hoá", "hòa", "hoà", "huế", "huệ",
        "quyết", "quyệt", "quỳnh", "quýt", "quỵt", "yếm", "yểng", "yết",
        "thuở",
    ]
    for word in valid_words:
        assert dfa.accepts(word) is True, f"Lẽ ra phải chấp nhận từ: {word}"

def test_dfa_invalid_syllables():
    dfa = VietnameseSyllableDFA()
    invalid_words = [
        "", "bcd", "ng", "123", "tiếng1", "ttrường", "việtk", "aaa", "aaaaa",
        "aeiou", "buaei", "ngha", "ka", "ce", "cê", "ci", "cy", "ge", "gê",
        "nge", "ngê", "ngi", "baing", "baich", "baot", "beom", "bâyng",
        "bàc", "bảch", "bãp", "bat", "tíeng", "tóan", "tíếng", "tóán", "khúyên",
    ]
    for word in invalid_words:
        assert dfa.accepts(word) is False, f"Lẽ ra phải từ chối từ: {word}"


def test_dfa_state_transitions():
    dfa = VietnameseSyllableDFA()
    assert dfa._transition("q0", "onset") == "q1"
    assert dfa._transition("q1", "vowel") == "q2"
    assert dfa._transition("q2", "coda") == "q3"
    assert dfa._transition("q3", "vowel") == "q_err"
    assert dfa._transition("q_err", "vowel") == "q_err"


def test_unicode_normalization():
    nfd_text = unicodedata.normalize("NFD", "Tiếng Việt")
    nfc_text = normalize_unicode(nfd_text, "NFC")
    assert unicodedata.is_normalized("NFC", nfc_text) is True
    assert nfc_text == "Tiếng Việt"

def test_process_telex():
    assert process_telex("Tieengs Vieetj") == "Tiếng Việt"
    assert process_telex("Toans roir racj") == "Toán rỏi rạc"
    assert process_telex("Toans rowif racj") == "Toán rời rạc"
    assert process_telex("dduwowngf") == "đường"
    assert process_telex("truwowngf") == "trường"
    assert process_telex("ar af") == "ả à"
    assert process_telex("oif roir") == "òi rỏi"
    assert process_telex("gif quas khuyeenr") == "gì quá khuyển"
    assert process_telex(
        "muaf mias luas tias thiaf chiuj diuf"
    ) == "mùa mía lúa tía thìa chịu dìu"
    assert process_telex("Ddawng Dduwowngf Aans Eechs") == "Đăng Đường Ấn Ếch"
    assert process_telex("Aans,\nEechs!") == "Ấn,\nẾch!"
    assert process_telex("s r") == "s r"

def test_process_vni():
    assert process_vni("Tie6ng1 Vie6t5") == "Tiếng Việt"
    assert process_vni("Toan1 ro7i2 rac5") == "Toán rời rạc"
    assert process_vni("d9u7o7ng2") == "đường"
    assert process_vni("tru7o7ng2") == "trường"
    assert process_vni(
        "mua2 mia1 lua1 tia1 thia2 chiu5 diu2"
    ) == "mùa mía lúa tía thìa chịu dìu"
    assert process_vni("A6n1 E6ch1") == "Ấn Ếch"
    assert process_vni("a61 a62 A61") == "ấ ầ Ấ"
    assert process_vni("2025 123 A2025\nTie6ng1!") == "2025 123 A2025\nTiếng!"
