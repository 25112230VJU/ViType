import unicodedata
from core.automata import VietnameseSyllableDFA
from core.vietnamese_ime import normalize_unicode, process_telex, process_vni

def test_dfa_valid_syllables():
    dfa = VietnameseSyllableDFA()
    valid_words = [
        "a", "em", "tiếng", "việt", "nghiêng", "khuya", "toán", "trường",
        "nghĩa", "kẻ", "qua", "cây", "cầu", "nếu", "ký", "kỹ", "kỳ",
    ]
    for word in valid_words:
        assert dfa.accepts(word) is True, f"Lẽ ra phải chấp nhận từ: {word}"

def test_dfa_invalid_syllables():
    dfa = VietnameseSyllableDFA()
    invalid_words = ["", "bcd", "ng", "123", "tiếng1", "ttrường", "việtk", "aaa", "aaaaa", "aeiou", "buaei", "ngha", "ka"]
    for word in invalid_words:
        assert dfa.accepts(word) is False, f"Lẽ ra phải từ chối từ: {word}"

def test_unicode_normalization():
    nfd_text = unicodedata.normalize("NFD", "Tiếng Việt")
    nfc_text = normalize_unicode(nfd_text, "NFC")
    assert unicodedata.is_normalized("NFC", nfc_text) is True
    assert nfc_text == "Tiếng Việt"

def test_process_telex():
    assert process_telex("Tieengs Vieetj") == "Tiếng Việt"
    assert process_telex("Toans rowif racj") == "Toán rời rạc"
    assert process_telex("dduwowngf") == "đường"
    assert process_telex("truwowngf") == "trường"

def test_process_vni():
    assert process_vni("Tie6ng1 Vie6t5") == "Tiếng Việt"
    assert process_vni("Toan1 ro7i2 rac5") == "Toán rời rạc"
    assert process_vni("d9u7o7ng2") == "đường"
    assert process_vni("tru7o7ng2") == "trường"
