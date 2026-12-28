import unicodedata

from hypothesis import given, strategies as st

from core.automata import RIMES_BY_FINAL, VietnameseSyllableDFA


VALID_SYLLABLES = ("tiếng", "việt", "ngũ", "quá", "hóa", "oằn")


@given(
    syllable=st.sampled_from(VALID_SYLLABLES),
    decomposed=st.booleans(),
    uppercase=st.booleans(),
    whitespace=st.text(alphabet=" \t\n", max_size=3),
)
def test_valid_syllables_are_stable_across_unicode_case_and_whitespace(
    syllable: str,
    decomposed: bool,
    uppercase: bool,
    whitespace: str,
) -> None:
    text = unicodedata.normalize("NFD" if decomposed else "NFC", syllable)
    if uppercase:
        text = text.upper()

    assert VietnameseSyllableDFA().accepts(f"{whitespace}{text}{whitespace}")


@given(
    syllable=st.sampled_from(VALID_SYLLABLES),
    suffix=st.sampled_from(("1", "!", "-")),
)
def test_syllables_with_nonletters_are_rejected(syllable: str, suffix: str) -> None:
    assert not VietnameseSyllableDFA().accepts(syllable + suffix)


def test_empty_rime_is_rejected() -> None:
    assert not VietnameseSyllableDFA._onset_matches_rime("b", "")


def test_rime_without_a_nucleus_is_rejected(monkeypatch) -> None:
    monkeypatch.setitem(RIMES_BY_FINAL, "c", {"c"})

    assert not VietnameseSyllableDFA().accepts("bc")


def test_non_accepting_terminal_state_is_rejected(monkeypatch) -> None:
    monkeypatch.setattr(VietnameseSyllableDFA, "accepting_states", set())

    assert not VietnameseSyllableDFA().accepts("a")
