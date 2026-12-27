import random
import unicodedata

import pytest

from core import error_gen as eg
from core.keyboard import KEY_NEIGHBORS, are_adjacent, base_letter
from core.levenshtein import levenshtein_fast

SYLLABLES = ["việt", "nghỉ", "trường", "sinh", "học", "xinh", "giữ", "nam", "đẹp",
             "quê", "kính", "chào", "tiếng", "mưa", "hoa", "nghĩ", "kia", "sáng",
             "năng", "đức", "mặt", "lên", "nắng", "dòng", "rừng", "nặng", "bầu"]


def rng():
    return random.Random(0)


# ---------- bàn phím ----------
def test_keyboard_neighbors():
    assert set(KEY_NEIGHBORS["e"]) == {"w", "r", "s", "d"}
    assert are_adjacent("e", "r")
    assert are_adjacent("ệ", "r")          # ký tự có dấu quy về chữ gốc
    assert not are_adjacent("a", "p")
    assert base_letter("đ") == "d"


# ---------- dấu ----------
def test_strip_and_tone_helpers():
    assert eg.strip_diacritics("việt") == "viet"
    assert eg.strip_diacritics("đẹp") == "dep"
    assert eg.remove_tone("việt") == "viêt"
    assert eg.remove_tone("mặt") == "măt"
    assert eg.get_tone("việt") == "\u0323" and eg.get_tone("viêt") is None


@pytest.mark.parametrize("word, mark, expected", [
    ("mặt", "\u0301", "mắt"),      # nặng -> sắc, giữ dấu trăng
    ("việt", "\u0301", "viết"),
    ("nghĩ", "\u0309", "nghỉ"),
    ("giữ", "\u0309", "giử"),
])
def test_set_tone_composes_correctly(word, mark, expected):
    out = eg.set_tone(word, mark)
    assert out == expected
    assert out == unicodedata.normalize("NFC", out)


# ---------- Telex ----------
@pytest.mark.parametrize("word, keys", [
    ("việt", "vieetj"), ("nghĩ", "nghix"), ("trường", "truwowngf"),
    ("đẹp", "ddepj"), ("mưa", "muwa"), ("nắng", "nawngs"), ("hoa", "hoa"),
])
def test_to_telex(word, keys):
    assert eg.to_telex(word) == keys


# ---------- từng loại lỗi ----------
def test_delete_insert_substitute_are_one_edit():
    for fn in (eg.gen_delete, eg.gen_insert, eg.gen_substitute_key):
        for s in SYLLABLES:
            w = fn(s, rng())
            if w:
                assert levenshtein_fast(w, s) == 1, (fn.__name__, s, w)


def test_substitute_uses_adjacent_key():
    for s in SYLLABLES:
        w = eg.gen_substitute_key(s, rng())
        diff = [i for i in range(len(s)) if s[i] != w[i]]
        assert len(diff) == 1 and are_adjacent(s[diff[0]], w[diff[0]])


def test_transpose_swaps_neighbours():
    w = eg.gen_transpose("việt", rng())
    assert sorted(w) == sorted("việt") and w != "việt"


def test_diacritic_errors():
    assert eg.gen_missing_diacritic("việt", rng()) == "viet"
    assert eg.gen_missing_diacritic("hoa", rng()) is None
    assert eg.gen_missing_tone("việt", rng()) == "viêt"
    assert eg.gen_missing_tone("hoa", rng()) is None
    for s in SYLLABLES:
        w = eg.gen_wrong_tone(s, rng())
        if w:
            assert eg.get_tone(w) != eg.get_tone(s)
            assert eg.strip_diacritics(w) == eg.strip_diacritics(s)


def test_confusions_and_rules():
    assert eg.gen_initial_confusion("sinh", rng()) == "xinh"
    assert eg.gen_initial_confusion("nắng", rng()) == "lắng"
    assert eg.gen_initial_confusion("nghỉ", rng()) is None      # ng/nh không phải n
    assert eg.gen_final_confusion("tiếng", rng()) == "tiến"
    assert eg.gen_final_confusion("chính", rng()) is None
    assert eg.gen_spelling_rule("nghỉ", rng()) == "ngỉ"
    assert eg.gen_spelling_rule("kia", rng()) == "cia"
    assert eg.gen_spelling_rule("khoa", rng()) is None


# ---------- sinh cả bộ ----------
def test_generate_is_deterministic_and_clean():
    a = eg.generate(SYLLABLES, per_type=5, seed=1)
    b = eg.generate(SYLLABLES, per_type=5, seed=1)
    c = eg.generate(SYLLABLES, per_type=5, seed=2)
    assert a == b and a != c
    valid = set(SYLLABLES)
    for r in a:
        assert r["wrong"] != r["correct"]
        assert r["wrong"] not in valid                      # không trùng từ hợp lệ
        assert r["correct"] in valid
        assert r["distance"] == levenshtein_fast(r["wrong"], r["correct"])
        assert r["error_type"] in eg.GENERATORS
    types = {r["error_type"] for r in a}
    assert types == set(eg.GENERATORS)                       # đủ mọi loại lỗi


def test_generate_respects_per_type_limit():
    rows = eg.generate(SYLLABLES, per_type=3)
    for t in eg.GENERATORS:
        assert sum(r["error_type"] == t for r in rows) <= 3


def test_vocabulary_excludes_real_words():
    # "việc" là từ thật nên không được xuất hiện như một lỗi của "việt"
    rows = eg.generate(["việt"], vocabulary=["việt", "việc"], per_type=50)
    assert all(r["wrong"] != "việc" for r in rows)


def test_csv_roundtrip(tmp_path):
    rows = eg.generate(SYLLABLES, per_type=4)
    path = tmp_path / "e.csv"
    eg.write_csv(rows, path)
    assert eg.read_csv(path) == rows