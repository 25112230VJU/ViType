"""Kiểm tra cách tổng hợp số đo, không phụ thuộc tốc độ máy chạy CI."""

import csv
import json
from types import SimpleNamespace

import pytest

from core import perf_stats


def test_summary_with_outlier():
    # 21 giá trị: Q1, Q2, Q3 ở chỉ số 5, 10, 15 sau khi sắp xếp.
    values = [500] + list(reversed(range(20)))
    assert perf_stats.summarize("test", values) == {
        "phep_do": "test", "q1_ms": 5, "median_ms": 10, "q3_ms": 15,
        "iqr_ms": 10, "p95_ms": 19, "max_ms": 500,
    }


def test_medians_are_per_query_in_milliseconds(monkeypatch):
    # Ba vòng, hai truy vấn. Mỗi cặp là thời điểm bắt đầu và kết thúc (giây).
    ticks = iter([0, .001, 1, 1.040, 2, 2.009, 3, 3.030, 4, 4.002, 5, 5.050])
    monkeypatch.setattr(perf_stats, "time", SimpleNamespace(perf_counter=ticks.__next__))
    calls = []
    result = perf_stats.per_query_median(calls.append, ["a", "b"], rounds=3)
    assert calls == ["a", "b"] * 3
    assert result == pytest.approx([2, 40])


def test_export_on_temporary_dictionary(tmp_path, monkeypatch):
    # main() tìm thư mục data tương đối với __file__. Chỉ ghi trong tmp_path.
    data = tmp_path / "data"
    data.mkdir()
    monkeypatch.setattr(perf_stats, "__file__", str(tmp_path / "core" / "perf_stats.py"))
    (data / "word_freq.json").write_text(
        json.dumps({"học": 10, "hỏi": 5, "việt": 4}), encoding="utf-8"
    )
    (data / "spelling_errors.csv").write_text("wrong\nhọcc\nviệtt\nhoỉ\n", encoding="utf-8")

    perf_stats.main()

    with (data / "perf_stats.csv").open(encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))
    costs = [row for row in rows if row["us_per_pair"]]
    assert len(costs) == 3
    assert all(float(row["us_per_pair"]) >= 0 for row in costs)
    timings = [row for row in rows if row["median_ms"]]
    labels = {f"{method} tol={r}" for method in ("BK-Tree", "Vét cạn") for r in (1, 2, 3)}
    assert len(rows) == 10
    assert {row["phep_do"] for row in timings} == labels | {"suggest()"}
    for row in timings:
        assert 0 <= float(row["q1_ms"]) <= float(row["median_ms"]) <= float(row["q3_ms"])
        assert float(row["q3_ms"]) <= float(row["p95_ms"]) <= float(row["max_ms"])
