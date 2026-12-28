from hypothesis import given, strategies as st

from core.levenshtein import levenshtein
from core.parallel_edit import EditIndex
from core.suggest import SpellChecker


word = st.text(alphabet="abcđạế", max_size=9)


@given(st.lists(word, max_size=24), word)
def test_all_distances(words, query):
    index = EditIndex(words)
    for radius in (0, 1, 2):
        expected = [(levenshtein(query, w), w) for w in set(words)]
        assert sorted(index.search(query, radius)) == sorted(x for x in expected if x[0] <= radius)


def test_ranking_and_ime_are_unchanged():
    sc = SpellChecker({"học": 8, "hoa": 3, "hỏi": 6, "tôi": 1, "tối": 9, "hiểu": 10})
    index = sc.index
    for query in ("tooi", "hojc", "hoi", "hieeur", "hoc5", "xyz", "học"):
        for structural in (False, True):
            sc.index = None
            expected = sc.suggest(query, check_structure=structural)
            sc.index = index
            assert sc.suggest(query, check_structure=structural) == expected
