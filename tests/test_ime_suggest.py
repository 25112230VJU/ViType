import pytest

from core.suggest import SpellChecker

WORD_FREQ = {
    "tôi": 100, "thôi": 300, "thối": 5, "tối": 80,
    "hiểu": 60, "tiêu": 90, "hiếu": 40,
    "học": 70, "hoặc": 200,
}


@pytest.fixture
def sc():
    return SpellChecker(WORD_FREQ)


def test_telex_keys_rank_first(sc):
    # "tooi" gần "thôi" (tần suất cao) hơn, nhưng giải mã Telex ra "tôi" phải đứng đầu
    out = sc.suggest("tooi")
    assert out[0]["word"] == "tôi"
    assert out[0]["source"] == "ime"


def test_partially_composed_telex(sc):
    # "hiêur": ê đã thành, dấu hỏi r còn là phím
    assert sc.suggest("hiêur")[0]["word"] == "hiểu"
    assert sc.suggest("hieeur")[0]["word"] == "hiểu"


def test_vni_keys_rank_first(sc):
    assert sc.suggest("to6i")[0]["word"] == "tôi"
    assert sc.suggest("hoc5")[0]["word"] == "học"

def test_edit_distance_results_still_present(sc):
    words = [o["word"] for o in sc.suggest("tooi", k=3)]
    assert words[0] == "tôi"
    assert len(words) == len(set(words))     # không trùng
    assert any(o["source"] == "edit" for o in sc.suggest("tooi", k=3))


def test_valid_word_untouched(sc):
    assert sc.suggest("tôi") == [{"word": "tôi", "dist": 0, "freq": 100}]


def test_ordinary_typo_is_not_hijacked(sc):
    out = sc.suggest("hocc")
    assert out and out[0]["source"] == "edit"


def test_use_ime_false_restores_old_behaviour(sc):
    sc.use_ime = False
    out = sc.suggest("tooi")
    assert all(o["source"] == "edit" for o in out)
    assert out[0]["word"] != "tôi"


def test_check_text_uses_ime(sc):
    errors = sc.check_text("Tôi hiêur bài")
    assert errors[0]["suggestions"][0] == "hiểu"


def test_check_text_vni_digits(sc):
    text = "to6i hoc5. Năm 2026, file mp3 và A12."
    errs = sc.check_text(text)
    by_orig = {e["original"]: e for e in errs}
    assert by_orig["to6i"]["suggestions"][0] == "tôi"
    assert by_orig["hoc5"]["suggestions"][0] == "học"
    for skipped in ("2026", "mp3", "A12"):
        assert skipped not in by_orig
    for e in errs:
        assert text[e["start"]:e["end"]] == e["original"]