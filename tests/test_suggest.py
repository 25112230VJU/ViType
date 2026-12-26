import json

import pytest

from core.suggest import SpellChecker, clean, default_tolerance

WORD_FREQ = {
    "việt nam": 100,
    "viết": 50,
    "việc": 80,
    "nghĩ": 30,
    "nghỉ": 40,
    "học sinh": 70,
    "xinh": 20,
    "sinh": 60,
}


@pytest.fixture
def sc():
    return SpellChecker(WORD_FREQ)


def test_syllables_split_and_freq_summed(sc):
    assert sc.syllable_freq["sinh"] == 60 + 70      # "sinh" riêng + trong "học sinh"
    assert sc.syllable_freq["việt"] == 100
    assert "việt nam" not in sc.syllable_freq       # chỉ lưu âm tiết
    assert len(sc) == len(sc.syllable_freq)


def test_correct_word_returns_itself(sc):
    assert sc.is_correct("Việt")                    # không phân biệt hoa/thường
    assert sc.suggest("việt") == [{"word": "việt", "dist": 0, "freq": 100}]


def test_missing_diacritics(sc):
    out = sc.suggest("viet", k=3)
    assert [o["word"] for o in out][:2] == ["việt", "viết"]   # cùng dist 1, việt phổ biến hơn
    assert all(o["dist"] <= 2 for o in out)


def test_tie_broken_by_frequency(sc):
    out = sc.suggest("nghi")
    assert [o["word"] for o in out][:2] == ["nghỉ", "nghĩ"]   # dist 1, nghỉ (40) > nghĩ (30)


def test_sorted_by_distance_then_frequency(sc):
    out = sc.suggest("viet", k=10)
    keys = [(o["dist"], -o["freq"], o["word"]) for o in out]
    assert keys == sorted(keys)


def test_k_limits_results(sc):
    assert len(sc.suggest("viet", k=1)) == 1


def test_nothing_close_returns_empty(sc):
    assert sc.suggest("zzzzzz") == []


def test_empty_and_multiword_input(sc):
    assert sc.suggest("") == []
    assert sc.suggest("   ") == []
    assert sc.suggest("việt nam") == []             # suggest chỉ nhận 1 âm tiết


def test_check_text(sc):
    errors = sc.check_text("hoc sinh viet nam")
    assert [e["word"] for e in errors] == ["hoc", "viet"]     # sinh, nam là âm tiết hợp lệ
    assert errors[0]["index"] == 0
    assert errors[0]["suggestions"] == ["học"]
    assert errors[1]["index"] == 2
    assert errors[1]["suggestions"][0] == "việt"


def test_check_text_all_correct(sc):
    assert sc.check_text("học sinh việt nam") == []


def test_default_tolerance():
    assert default_tolerance("hoc") == 1
    assert default_tolerance("viet") == 2


def test_clean():
    assert clean("  VIỆT   Nam ") == "việt nam"


def test_from_json(tmp_path):
    path = tmp_path / "word_freq.json"
    path.write_text(json.dumps(WORD_FREQ, ensure_ascii=False), encoding="utf-8")
    sc = SpellChecker.from_json(path)
    assert sc.suggest("viet")[0]["word"] == "việt"
    

def test_check_text_ignores_punctuation():
    sc = SpellChecker({"tôi đi học": 100, "ở trường": 90, "xin chào bạn": 80})
    assert sc.check_text("Tôi đi học ở trường.") == []
    assert sc.check_text("Xin chào bạn!") == []


def test_check_text_positions_use_original_text():
    sc = SpellChecker({"tôi đi học": 100, "ở trường": 90})
    text = "Tôi đi hocc, ở trường."
    errors = sc.check_text(text)
    assert [e["original"] for e in errors] == ["hocc"]
    assert text[errors[0]["start"]:errors[0]["end"]] == "hocc"