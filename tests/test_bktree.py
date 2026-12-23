import random

import pytest

from core.bktree import BKTree, brute_force_search

WORDS = ["book", "books", "cake", "boo", "boon", "cook", "cape", "cart"]


def test_empty_tree():
    t = BKTree()
    assert len(t) == 0
    assert t.search("abc", 2) == []


def test_add_and_size_and_duplicates():
    t = BKTree()
    assert t.add("việt") is True
    assert t.add("việt") is False           # trùng
    assert t.add("viet") is True
    assert len(t) == 2


def test_nfc_nfd_counted_once():
    import unicodedata
    t = BKTree()
    t.add(unicodedata.normalize("NFC", "việt"))
    assert t.add(unicodedata.normalize("NFD", "việt")) is False


def test_small_example():
    t = BKTree()
    t.extend(WORDS)
    assert t.search("book", 0) == [(0, "book")]
    assert t.search("book", 1) == [(0, "book"), (1, "boo"), (1, "books"),
                                   (1, "boon"), (1, "cook")]


@pytest.mark.parametrize("tol", [0, 1, 2, 3])
def test_matches_brute_force_small(tol):
    t = BKTree()
    t.extend(WORDS)
    for q in ["book", "cave", "xyz", "", "boooks"]:
        assert t.search(q, tol) == brute_force_search(WORDS, q, tol)


def test_matches_brute_force_random_vietnamese_like():
    rng = random.Random(42)
    onset = ["", "b", "c", "ch", "d", "g", "gi", "h", "kh", "l", "m", "n",
             "ng", "nh", "ph", "qu", "r", "s", "t", "th", "tr", "v", "x"]
    vowel = ["a", "ă", "â", "e", "ê", "i", "o", "ô", "ơ", "u", "ư", "y",
             "ia", "ua", "ươ", "iê", "uô"]
    tone = ["", "s", "f", "r", "x", "j"]          # ký tự thêm vào cho đa dạng
    coda = ["", "c", "ch", "m", "n", "ng", "nh", "p", "t"]
    words = {rng.choice(onset) + rng.choice(vowel) + rng.choice(coda) + rng.choice(tone)
             for _ in range(1500)}
    t = BKTree()
    t.extend(words)
    assert len(t) == len(words)

    queries = rng.sample(sorted(words), 40) + ["thuowng", "nghieng", "zzz", "ăn"]
    for q in queries:
        for tol in (0, 1, 2, 3):
            assert t.search(q, tol) == brute_force_search(words, q, tol)


def test_pruning_visits_fewer_nodes_than_brute_force():
    rng = random.Random(1)
    letters = "abcdefghijklmnopqrstuvwxyz"
    words = {"".join(rng.choice(letters) for _ in range(rng.randint(4, 8)))
             for _ in range(3000)}
    t = BKTree()
    t.extend(words)
    t.search("hello", 1)
    assert t.last_visited < len(t)          # có cắt tỉa thật sự
    print("visited", t.last_visited, "of", len(t))
    

def test_small_dictionary_like_article():
    """Từ điển nhỏ tự tạo (kiểu ví dụ của bài), query "oop", TOL = 2."""
    t = BKTree()
    t.extend(["help", "hell", "hello", "loop", "helps", "shell", "helper",
              "poop", "troop"])
    assert [w for _, w in t.search("oop", 2)] == ["loop", "poop", "troop"]


def test_search_and_get_similar_words_are_same():
    t = BKTree()
    t.extend(WORDS)
    assert t.search("book", 2) == t.get_similar_words("book", 2)