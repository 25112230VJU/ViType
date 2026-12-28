"""Kiểm thử F1, F4 và bất biến top-k của T1 trên dữ liệu nhỏ, độc lập."""

import unicodedata
from collections import Counter

import pytest
from hypothesis import given, settings, strategies as st

from core.word_suggestion import BigramModel, RadixTree, Trie, ViTypeSuggestionEngine


def brute_force(freq, prefix, k):
    matches = [word for word in freq if word.startswith(prefix)]
    return sorted(matches, key=lambda w: (-freq[w], len(w), w))[:k]


# Bảng chữ cái nhỏ tạo nhiều đường đi chung và trường hợp đồng hạng.
words = st.text(alphabet="abcđọá", min_size=1, max_size=6)


@settings(max_examples=80, derandomize=True, deadline=None)
@given(st.dictionaries(words, st.integers(1, 5), min_size=1, max_size=12),
       st.integers(1, 5))
def test_prefix_indexes_match_brute_force(entries, k):
    trie, radix = Trie(k=k), RadixTree()
    freq = {}
    for word, count in entries.items():
        freq[word] = count
        trie.insert(word, count)
        radix.insert(word, count)

        # Sau mỗi lần chèn, chỉ các nút trên đường đi vừa chèn có thể đổi.
        node = trie.root
        for i in range(len(word) + 1):
            if i:
                node = node.children[word[i - 1]]
            expected = brute_force(freq, word[:i], k)
            assert node.top_k == [(freq[w], w) for w in expected]

    for prefix in {w[:i] for w in freq for i in range(1, len(w) + 1)}:
        expected = brute_force(freq, prefix, k)
        assert trie.suggest(prefix, k) == expected
        assert radix.suggest(prefix, k) == expected


@pytest.mark.parametrize("tree_type", [Trie, RadixTree])
def test_prefix_splits_and_ties(tree_type):
    tree = tree_type()
    for word in ("học sinh", "học sinh giỏi", "học tập", "học phí", "học"):
        tree.insert(word, 2)
    assert tree.suggest("học", 3) == ["học", "học phí", "học tập"]
    assert tree.suggest("học s") == ["học sinh", "học sinh giỏi"]
    assert tree.suggest("học sá") == []
    tree.insert("HỌC   SINH", 7)
    assert tree.suggest("học", 2) == ["học sinh", "học"]


@pytest.mark.parametrize("tree_type", [Trie, RadixTree])
def test_empty_and_missing_prefix(tree_type):
    tree = tree_type()
    tree.insert("   ")
    assert tree.node_count == 1
    assert tree.suggest("học") == []
    tree.insert("học")
    assert tree.suggest("  ") == []
    assert tree.suggest("xyz") == []


@settings(max_examples=80, derandomize=True, deadline=None)
@given(st.lists(st.lists(st.sampled_from(["học", "tập", "sinh", "viên", "đi"]),
                         max_size=9), max_size=10), st.integers(1, 5))
def test_bigram_matches_adjacent_counts(sentences, k):
    model = BigramModel()
    pairs = Counter()
    for tokens in sentences:
        model.train_sentence("  ".join(tokens))
        pairs.update(zip(tokens, tokens[1:]))

    for prev in {w for sentence in sentences for w in sentence} | {"xyz"}:
        candidates = [nxt for left, nxt in pairs if left == prev]
        expected = sorted(candidates, key=lambda w: (-pairs[prev, w], w))[:k]
        assert model.predict_next(prev.upper(), k) == expected


@pytest.fixture
def engine(monkeypatch):
    # Không tải kho dữ liệu thật hoặc thay đổi engine dùng chung.
    monkeypatch.setattr(ViTypeSuggestionEngine, "load_all", lambda self: None)
    return ViTypeSuggestionEngine()


def test_accent_collisions_and_unicode(engine):
    for phrase in ["đường đi", "đường đi", "dương lịch"]:
        engine.learn_new_word(phrase)
    assert engine.suggest_words("  DUONG ") == ["đường đi", "dương lịch"]
    assert engine.suggest_words(unicodedata.normalize("NFD", "ĐƯỜNG")) == ["đường đi"]
    assert engine.suggest_words("dương") == ["dương lịch"]
    assert engine.predict_next_word("ĐƯỜNG") == ["đi"]


def test_learning_promotes_word_in_all_indexes(engine):
    engine.learn_new_word("   ")
    assert engine.word_freq == {}
    for suffix in ["bài", "đàn", "vẽ", "hát", "bơi", "trực tuyến"]:
        engine.learn_new_word("học " + suffix)
    assert "học trực tuyến" not in engine.suggest_words("học")
    engine.learn_new_word("  HỌC   trực tuyến ")
    assert engine.word_freq["học trực tuyến"] == 2
    expected = brute_force(engine.word_freq, "học", 5)
    assert expected[0] == "học trực tuyến"
    assert engine.suggest_words("hoc") == expected
    assert engine.suggest_words("học") == expected
    assert engine.radix.suggest("học") == expected
    assert engine.predict_next_word("học", 1) == ["trực"]
    assert engine.predict_next_word("trực") == ["tuyến"]
