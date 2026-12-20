import unicodedata

import pytest

from core.levenshtein import levenshtein, levenshtein_bounded


@pytest.mark.parametrize("a, b, expected", [
    ("", "", 0),
    ("abc", "", 3),
    ("", "abc", 3),
    ("abc", "abc", 0),
    ("kitten", "sitting", 3),
    ("flaw", "lawn", 2),
    ("viet", "việt", 1),    # thiếu dấu mũ và dấu nặng nằm trong 1 ký tự
    ("nghĩ", "nghỉ", 1),    # sai dấu ngã/hỏi
    ("sinh", "xinh", 1),    # lỗi s/x
    ("trường", "chường", 2),   # lỗi tr/ch: 2 ký tự
])
def test_known_values(a, b, expected):
    assert levenshtein(a, b) == expected


def test_symmetry():
    assert levenshtein("tiếng", "tieng") == levenshtein("tieng", "tiếng")


def test_triangle_inequality():
    a, b, c = "học", "hoc", "hộc"
    assert levenshtein(a, c) <= levenshtein(a, b) + levenshtein(b, c)


def test_unicode_nfc_nfd_equal():
    nfc = unicodedata.normalize("NFC", "việt")
    nfd = unicodedata.normalize("NFD", "việt")
    assert nfc != nfd
    assert levenshtein(nfc, nfd) == 0


@pytest.mark.parametrize("a, b", [
    ("kitten", "sitting"), ("việt nam", "viet nam"), ("", "abcd"), ("abc", "xyz"),
])
@pytest.mark.parametrize("max_dist", [0, 1, 2, 3, 5])
def test_bounded_matches_full(a, b, max_dist):
    full = levenshtein(a, b)
    expected = full if full <= max_dist else max_dist + 1
    assert levenshtein_bounded(a, b, max_dist) == expected