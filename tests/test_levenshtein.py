import random
import unicodedata

import pytest

from core.levenshtein import (
    build_table,
    edit_operations,
    levenshtein,
    levenshtein_bounded,
    levenshtein_fast,
)

CASES = [
    ("", "", 0),
    ("abc", "", 3),
    ("", "abc", 3),
    ("abc", "abc", 0),
    ("kitten", "sitting", 3),
    ("flaw", "lawn", 2),
    ("viet", "việt", 1),       # thiếu dấu: ký tự "ệ" là 1 ký tự
    ("nghĩ", "nghỉ", 1),       # sai dấu ngã/hỏi
    ("sinh", "xinh", 1),       # lỗi s/x
    ("trường", "chường", 2),   # lỗi tr/ch: 2 ký tự
]


@pytest.mark.parametrize("a, b, expected", CASES)
def test_known_values(a, b, expected):
    assert levenshtein(a, b) == expected


@pytest.mark.parametrize("a, b, expected", CASES)
def test_fast_version_matches(a, b, expected):
    assert levenshtein_fast(a, b) == expected


def test_table_shape_and_corners():
    dp = build_table("abc", "ab")
    assert len(dp) == 4 and len(dp[0]) == 3
    assert dp[0] == [0, 1, 2]                    # hàng đầu
    assert [row[0] for row in dp] == [0, 1, 2, 3]  # cột đầu
    assert dp[-1][-1] == 1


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


def apply_ops(ops):
    """Dựng lại chuỗi đích từ danh sách thao tác."""
    out = []
    for op in ops:
        if op[0] == "giữ":
            out.append(op[1])
        elif op[0] == "thay":
            out.append(op[2])
        elif op[0] == "chèn":
            out.append(op[1])
        # "xóa": không thêm gì
    return "".join(out)


@pytest.mark.parametrize("a, b, expected", CASES)
def test_edit_operations(a, b, expected):
    ops = edit_operations(a, b)
    cost = sum(1 for op in ops if op[0] != "giữ")
    assert cost == expected                      # số thao tác = khoảng cách
    assert apply_ops(ops) == unicodedata.normalize("NFC", b)  # áp dụng ra đúng b


@pytest.mark.parametrize("a, b", [
    ("kitten", "sitting"), ("việt nam", "viet nam"), ("", "abcd"), ("abc", "xyz"),
])
@pytest.mark.parametrize("max_dist", [0, 1, 2, 3, 5])
def test_bounded_matches_full(a, b, max_dist):
    full = levenshtein(a, b)
    expected = full if full <= max_dist else max_dist + 1
    assert levenshtein_bounded(a, b, max_dist) == expected


def test_three_versions_agree_on_random_strings():
    rng = random.Random(0)
    alphabet = "abcdeăâêôơư àáảãạ"
    for _ in range(500):
        a = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 8)))
        b = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 8)))
        d = levenshtein(a, b)
        assert levenshtein_fast(a, b) == d
        assert levenshtein_bounded(a, b, 3) == (d if d <= 3 else 4)