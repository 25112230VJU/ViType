from core.evaluate import benchmark, evaluate_accuracy
from core.suggest import SpellChecker

WORD_FREQ = {"việt nam": 100, "viết": 50, "việc": 80, "nghĩ": 30, "nghỉ": 40,
             "học sinh": 70, "xinh": 20, "sinh": 60}


def make():
    return SpellChecker(WORD_FREQ)


def test_accuracy_counts():
    rows = [
        {"wrong": "viet", "correct": "việt", "error_type": "missing_diacritic", "distance": 1},
        {"wrong": "viet", "correct": "viết", "error_type": "missing_diacritic", "distance": 1},
        {"wrong": "nghi", "correct": "nghĩ", "error_type": "missing_tone", "distance": 1},
        {"wrong": "zzzzz", "correct": "sinh", "error_type": "other", "distance": 5},
    ]
    res = {r["error_type"]: r for r in evaluate_accuracy(make(), rows)}
    assert res["missing_diacritic"]["n"] == 2
    assert res["missing_diacritic"]["top1_pct"] == 50.0      # việt đúng, viết chỉ ở Top-2
    assert res["missing_diacritic"]["top3_pct"] == 100.0
    assert res["missing_tone"]["top1_pct"] == 0.0            # nghỉ (40) xếp trước nghĩ (30)
    assert res["missing_tone"]["top3_pct"] == 100.0
    assert res["other"]["top3_pct"] == 0.0
    assert res["ALL"]["n"] == 4 and res["ALL"]["top3_pct"] == 75.0


def test_benchmark_checks_equality_and_reports():
    out = benchmark(make(), ["viet", "nghi", "hoc"], tols=(1, 2))
    assert [r["tol"] for r in out] == [1, 2]
    assert all(r["queries"] == 3 and r["dictionary_size"] == 9 for r in out)