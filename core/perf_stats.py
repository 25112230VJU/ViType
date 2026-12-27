"""Đo hiệu năng có thống kê (trung vị, tứ phân vị) cho mục 6.4 của báo cáo.

Chạy:  python -m core.perf_stats
Ghi kết quả ra data/perf_stats.csv và in 3 bảng:
  1. Chi phí một phép tính khoảng cách: bảng đầy đủ, hai hàng, có ngưỡng.
  2. BK-Tree so với vét cạn theo ngưỡng sai.
  3. Thời gian một lần gọi suggest() (đầu-cuối).
Mỗi con số là trung vị của nhiều vòng đo; IQR = Q3 - Q1 tính trên các truy vấn.
"""
import csv
import random
import statistics
import time
from pathlib import Path

from core.levenshtein import levenshtein, levenshtein_bounded, levenshtein_fast
from core.suggest import SpellChecker

ROUNDS = 3        # số vòng lặp cho mỗi phép đo
QUERIES = 100     # số truy vấn lấy từ bộ lỗi


def quartiles(values: list[float]) -> tuple[float, float, float]:
    """(Q1, trung vị, Q3)."""
    q = statistics.quantiles(values, n=4, method="inclusive")
    return q[0], q[1], q[2]


def per_query_median(func, queries, rounds=ROUNDS) -> list[float]:
    """Thời gian (ms) của từng truy vấn = trung vị qua các vòng đo."""
    times = [[] for _ in queries]
    for _ in range(rounds):
        for i, q in enumerate(queries):
            t0 = time.perf_counter()
            func(q)
            times[i].append((time.perf_counter() - t0) * 1000)
    return [statistics.median(t) for t in times]


def summarize(name: str, values: list[float]) -> dict:
    q1, med, q3 = quartiles(values)
    ordered = sorted(values)
    p95 = ordered[min(len(ordered) - 1, int(0.95 * len(ordered)))]
    return {"phep_do": name, "q1_ms": round(q1, 4), "median_ms": round(med, 4),
            "q3_ms": round(q3, 4), "iqr_ms": round(q3 - q1, 4),
            "p95_ms": round(p95, 4), "max_ms": round(max(values), 4)}


def pair_cost(words: list[str], rng: random.Random) -> list[dict]:
    pairs = [(rng.choice(words), rng.choice(words)) for _ in range(2000)]
    rows = []
    for name, func in (("bang day du", levenshtein),
                       ("hai hang", levenshtein_fast),
                       ("co nguong (2)", lambda a, b: levenshtein_bounded(a, b, 2))):
        runs = []
        for _ in range(ROUNDS):
            t0 = time.perf_counter()
            for a, b in pairs:
                func(a, b)
            runs.append((time.perf_counter() - t0) / len(pairs) * 1e6)
        rows.append({"phep_do": f"khoang cach: {name}", "us_per_pair": round(statistics.median(runs), 2)})
    return rows


def main() -> None:
    data = Path(__file__).resolve().parent.parent / "data"
    sc = SpellChecker.from_json(data / "word_freq.json")
    words = list(sc.syllable_freq)
    rng = random.Random(0)

    errors_csv = data / "spelling_errors.csv"
    with errors_csv.open("r", encoding="utf-8-sig", newline="") as f:
        wrong = [r["wrong"] for r in csv.DictReader(f)]
    queries = rng.sample(wrong, min(QUERIES, len(wrong)))

    out = []
    print(f"Từ điển {len(words)} âm tiết | {len(queries)} truy vấn | {ROUNDS} vòng\n")

    print("== 1. Chi phí một phép tính khoảng cách (micro giây / cặp) ==")
    for r in pair_cost(words, rng):
        print(f"  {r['phep_do']:<36} {r['us_per_pair']:>8} µs")
        out.append(r)

    print("\n== 2. BK-Tree so với vét cạn (ms / truy vấn) ==")
    head = f"  {'phép đo':<22}{'Q1':>9}{'trung vị':>10}{'Q3':>9}{'IQR':>9}{'p95':>9}{'max':>9}"
    print(head)
    for tol in (1, 2, 3):
        bk = per_query_median(lambda q: sc.tree.search(q, tol), queries)
        br = per_query_median(
            lambda q: [w for w in words if levenshtein_fast(q, w) <= tol], queries)
        for label, vals in ((f"BK-Tree tol={tol}", bk), (f"Vét cạn tol={tol}", br)):
            s = summarize(label, vals)
            out.append(s)
            print(f"  {label:<22}{s['q1_ms']:>9}{s['median_ms']:>10}{s['q3_ms']:>9}"
                  f"{s['iqr_ms']:>9}{s['p95_ms']:>9}{s['max_ms']:>9}")

    print("\n== 3. suggest() đầu-cuối (ms / truy vấn), ngưỡng gợi ý < 20 ms ==")
    vals = per_query_median(lambda q: sc.suggest(q), queries)
    s = summarize("suggest()", vals)
    out.append(s)
    print(head)
    print(f"  {'suggest()':<22}{s['q1_ms']:>9}{s['median_ms']:>10}{s['q3_ms']:>9}"
          f"{s['iqr_ms']:>9}{s['p95_ms']:>9}{s['max_ms']:>9}")
    over = sum(v >= 20 for v in vals)
    print(f"  Số truy vấn chậm hơn 20 ms: {over}/{len(vals)}")

    keys = sorted({k for r in out for k in r})
    path = data / "perf_stats.csv"
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(out)
    print(f"\nĐã ghi {path}")


if __name__ == "__main__":
    main()