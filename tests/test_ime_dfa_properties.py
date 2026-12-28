"""Đối chiếu Telex, VNI và DFA ở ranh giới giữa bộ gõ và âm tiết."""

import unicodedata

import pytest
from hypothesis import given, settings, strategies as st

from core.automata import VietnameseSyllableDFA
from core.vietnamese_ime import process_telex, process_vni


# Kết quả mong đợi độc lập với bảng ánh xạ trong mã nguồn.
EXAMPLES = [
    ("ddawtj", "d9a8t5", "đặt"),
    ("dduwowngf", "d9u7o7ng2", "đường"),
    ("huees", "hue61", "huế"),
    ("thuowr", "thuo73", "thuở"),
    ("khuyeens", "khuye6n1", "khuyến"),
    ("quyeets", "quye6t1", "quyết"),
    ("giaos", "giao1", "giáo"),
    ("nghix", "nghi4", "nghĩ"),
    ("Tooi", "To6i", "Tôi"),
    ("VIEETJ", "VIE6T5", "VIỆT"),
]


def test_equivalent_keystrokes_produce_valid_nfc_syllables():
    dfa = VietnameseSyllableDFA()
    for telex, vni, expected in EXAMPLES:
        assert process_telex(telex) == process_vni(vni) == expected
        assert unicodedata.is_normalized("NFC", expected)
        assert dfa.accepts(expected), expected
        assert dfa.accepts(unicodedata.normalize("NFD", expected)), expected


@settings(max_examples=60, derandomize=True, deadline=None)
@given(st.lists(st.sampled_from(EXAMPLES), min_size=1, max_size=8),
       st.sampled_from([" ", ",  ", "\t", "\r\n", " — ", " (2026) "]))
def test_conversion_preserves_separators_and_case(words, separator):
    telex, vni, expected = (separator.join(column) + "!" for column in zip(*words))
    assert process_telex(telex) == expected
    assert process_vni(vni) == expected


def test_change_or_clear_existing_tone():
    for telex, vni, expected in zip("zfsrxj", "021345", "aàáảãạ"):
        assert process_telex("mà" + telex) == "m" + expected
        assert process_vni("mà" + vni) == "m" + expected


@pytest.mark.parametrize("final", ["c", "ch", "p", "t"])
def test_stop_finals_only_accept_sac_and_nang(final):
    dfa = VietnameseSyllableDFA()
    for vowel in "aàáảãạ":
        word = "b" + vowel + final
        assert dfa.accepts(word) == (vowel in "áạ"), word


def test_tone_position_and_multiple_tones():
    dfa = VietnameseSyllableDFA()
    for valid, misplaced, doubled in [
        ("toán", "tóan", "tóán"),
        ("tiếng", "tíêng", "tíếng"),
        ("khuyến", "khúyên", "khúyến"),
    ]:
        assert dfa.accepts(valid)
        assert not dfa.accepts(misplaced)
        assert not dfa.accepts(doubled)


def test_error_state_absorbs_every_segment_and_coda_is_terminal():
    dfa = VietnameseSyllableDFA()
    for segment in ("onset", "vowel", "coda"):
        assert dfa._transition("q_err", segment) == "q_err"
        assert dfa._transition("q3", segment) == "q_err"
