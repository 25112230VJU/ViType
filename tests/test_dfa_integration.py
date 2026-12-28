import unicodedata

from core.suggest import SpellChecker


def test_dictionary_entry_still_needs_valid_structure():
    checker = SpellChecker({"ka": 100, "ca": 50, "ba": 20, "kb": 70})
    errors = checker.check_text("😀 Ka!", k=2)
    assert len(errors) == 1
    issue = errors[0]
    assert issue["original"] == "Ka"
    assert (issue["start"], issue["end"]) == (2, 4)
    assert issue["suggestions"] == ["Ca", "Ba"]


def test_known_phrase_does_not_license_isolated_syllable():
    checker = SpellChecker({"ka beo": 10, "ca": 1, "tp": 2})
    assert checker.check_text("Ka beo, TP.") == []
    assert [e["word"] for e in checker.check_text("ka, beo")] == ["ka"]
    assert [e["word"] for e in checker.check_text("tp")] == ["tp"]


def test_valid_structure_still_needs_dictionary_entry():
    checker = SpellChecker({"ca": 10})
    assert checker.dfa.accepts("ba")
    assert checker.check_text("ba")[0]["suggestions"] == ["ca"]


def test_known_words_outside_current_rime_table():
    text = "Gửi ngửi chửi cửi gìn video ôtô"
    checker = SpellChecker({w: 10 for w in text.split()})
    assert checker.check_text(unicodedata.normalize("NFD", text)) == []


def test_known_malformed_word_without_candidate():
    checker = SpellChecker({"abc": 10})
    assert checker.check_text("abc")[0]["suggestions"] == []
