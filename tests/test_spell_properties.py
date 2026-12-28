"""Kiểm thử thuộc tính cho khoảng cách chỉnh sửa và cắt tỉa BK-Tree."""

import unicodedata

from hypothesis import given, settings, strategies as st

from core.bktree import BKTree
from core.levenshtein import levenshtein, levenshtein_bounded, levenshtein_fast


def nfc(text):
    return unicodedata.normalize("NFC", text)


# Bảng chữ nhỏ để tạo nhiều từ gần nhau, kể cả chuỗi rỗng và dấu tách rời.
word = st.text(alphabet="abcđêọệươ \u0301\u0323", max_size=8)
cases = settings(max_examples=100, derandomize=True, deadline=None)


@cases
@given(word, word, word)
def test_metric_on_normalized_strings(a, b, c):
    distance = levenshtein(a, b)
    assert (distance == 0) == (nfc(a) == nfc(b))
    assert abs(len(nfc(a)) - len(nfc(b))) <= distance <= max(len(nfc(a)), len(nfc(b)))
    assert distance == levenshtein(b, a)
    assert distance <= levenshtein(a, c) + levenshtein(c, b)


@cases
@given(word, word)
def test_optimized_versions_at_threshold(a, b):
    distance = levenshtein(a, b)
    assert levenshtein_fast(a, b) == distance
    assert levenshtein_fast(unicodedata.normalize("NFD", a), b) == distance
    for radius in {0, 1, 2, max(0, distance - 1), distance, distance + 1}:
        assert levenshtein_bounded(a, b, radius) == min(distance, radius + 1)


def check_branch_labels(node):
    """Mọi hậu duệ của cạnh k phải cách nút cha của cạnh đúng k."""
    words = [node.word]
    for label, child in node.children.items():
        assert label > 0
        descendants = check_branch_labels(child)
        assert all(levenshtein(node.word, w) == label for w in descendants)
        words.extend(descendants)
    return words


@cases
@given(st.lists(word, min_size=1, max_size=12))
def test_branch_labels_and_duplicate_insertion(entries):
    tree = BKTree()
    tree.extend(entries)
    assert not tree.add(unicodedata.normalize("NFD", entries[0]))
    expected = {nfc(w) for w in entries}
    assert len(tree) == len(expected)
    assert sorted(check_branch_labels(tree.root)) == sorted(expected)


@cases
@given(st.lists(word, max_size=12), word)
def test_pruning_matches_full_table_scan(entries, query):
    # Vét cạn bằng bảng đầy đủ, độc lập với bản hai hàng dùng trong cây.
    distances = sorted((levenshtein(query, w), w) for w in {nfc(s) for s in entries})
    for order in (entries, reversed(entries)):
        tree = BKTree()
        tree.extend(order)
        for radius in (0, 1, 2, 3):
            expected = [pair for pair in distances if pair[0] <= radius]
            assert tree.search(query, radius) == expected


def test_pruning_keeps_both_boundary_edges():
    # d("aa", "bb") = 2. Cả hai cạnh 1 và 3 đều có đáp án cách truy vấn 1.
    tree = BKTree()
    tree.extend(["aa", "ab", "bbb"])
    assert tree.search("bb", 1) == [(1, "ab"), (1, "bbb")]
