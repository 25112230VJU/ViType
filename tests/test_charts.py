import pytest

from core.charts import label_of, make_charts, read_rows, vi_number

ACC = [
    {"error_type": "insert", "n": 10, "top1_pct": 85.0, "top3_pct": 96.5},
    {"error_type": "delete", "n": 10, "top1_pct": 17.5, "top3_pct": 29.5},
    {"error_type": "ALL", "n": 20, "top1_pct": 51.0, "top3_pct": 63.0},
]
BENCH = [
    {"tol": 1, "dictionary_size": 100, "queries": 10, "bktree_ms": 2.0,
     "bruteforce_ms": 20.0, "speedup": 10.0, "visited_pct": 8.0},
    {"tol": 2, "dictionary_size": 100, "queries": 10, "bktree_ms": 9.0,
     "bruteforce_ms": 20.0, "speedup": 2.2, "visited_pct": 40.0},
]


def test_vi_number_uses_decimal_comma():
    assert vi_number(12.5) == "12,5"
    assert vi_number(20.0) == "20,0"
    assert vi_number(7.219, 2) == "7,22"


def test_label_of_known_and_unknown():
    assert label_of("insert") == "Thừa ký tự"
    assert label_of("loai_moi") == "loai_moi"


def test_read_rows_converts_numbers(tmp_path):
    p = tmp_path / "x.csv"
    p.write_text("error_type,n,top1_pct\ninsert,200,85.0\n", encoding="utf-8-sig")
    rows = read_rows(p)
    assert rows == [{"error_type": "insert", "n": 200.0, "top1_pct": 85.0}]


def test_make_charts_writes_images(tmp_path):
    pytest.importorskip("matplotlib")
    assert make_charts(ACC, BENCH, tmp_path)
    assert (tmp_path / "accuracy_by_type.png").stat().st_size > 0
    assert (tmp_path / "bktree_vs_bruteforce.png").stat().st_size > 0


def test_make_charts_comparison_and_suffix(tmp_path):
    pytest.importorskip("matplotlib")
    comp = [{"error_type": r["error_type"], "n": r["n"],
             "base_top1": r["top1_pct"], "new_top1": min(100.0, r["top1_pct"] + 5),
             "base_top3": r["top3_pct"], "new_top3": min(100.0, r["top3_pct"] + 3)}
            for r in ACC]
    assert make_charts(comp, BENCH, tmp_path, suffix="_x")
    assert (tmp_path / "accuracy_by_type_x.png").exists()