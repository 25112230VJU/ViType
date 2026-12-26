"""Đánh giá bộ sửa lỗi chính tả: độ chính xác Top-1/Top-3 và hiệu năng BK-Tree.

Chạy:  python -m core.evaluate
Đọc:   data/word_freq.json, data/spelling_errors.csv (tự sinh nếu chưa có)
Ghi:   data/eval_accuracy.csv, data/eval_benchmark.csv
       và biểu đồ data/charts/*.png (nếu đã cài matplotlib)
"""
import csv
import random
import time
from collections import defaultdict
from pathlib import Path

from core.error_gen import generate, read_csv, write_csv
from core.levenshtein import levenshtein_fast
from core.suggest import SpellChecker


# ----------------------------------------------------------------------
# 1. Độ chính xác
# ----------------------------------------------------------------------
def evaluate_accuracy(sc: SpellChecker, rows: list[dict], k: int = 3) -> list[dict]:
    """Top-1: gợi ý đầu tiên là đáp án. Top-3: đáp án nằm trong 3 gợi ý đầu.
    Trả về một dòng cho mỗi loại lỗi và một dòng "ALL" cho toàn bộ."""
    acc = defaultdict(lambda: {"n": 0, "top1": 0, "top3": 0, "ms": 0.0, "visited": 0})
    for r in rows:
        t0 = time.perf_counter()
        suggestions = sc.suggest(r["wrong"], k=k)
        elapsed = (time.perf_counter() - t0) * 1000
        words = [s["word"] for s in suggestions]
        for key in (r["error_type"], "ALL"):
            a = acc[key]
            a["n"] += 1
            a["top1"] += words[:1] == [r["correct"]]
            a["top3"] += r["correct"] in words[:3]
            a["ms"] += elapsed
            a["visited"] += sc.tree.last_visited
    out = []
    for key in [t for t in acc if t != "ALL"] + ["ALL"]:
        a = acc[key]
        n = a["n"]
        out.append({
            "error_type": key, "n": n,
            "top1_pct": round(100 * a["top1"] / n, 1),
            "top3_pct": round(100 * a["top3"] / n, 1),
            "avg_ms": round(a["ms"] / n, 4),
            "avg_nodes_visited": round(a["visited"] / n, 1),
        })
    return out


# ----------------------------------------------------------------------
# 2. Hiệu năng: BK-Tree so với vét cạn
# ----------------------------------------------------------------------
def _brute(words: list[str], query: str, tol: int) -> list[tuple[int, str]]:
    res = []
    for w in words:
        d = levenshtein_fast(query, w)
        if d <= tol:
            res.append((d, w))
    return sorted(res)


def benchmark(sc: SpellChecker, queries: list[str], tols=(1, 2, 3)) -> list[dict]:
    words = list(sc.syllable_freq)
    out = []
    for tol in tols:
        bk_ms = br_ms = visited = 0.0
        for q in queries:
            t0 = time.perf_counter()
            bk = sc.tree.search(q, tol)
            bk_ms += (time.perf_counter() - t0) * 1000
            visited += sc.tree.last_visited
            t0 = time.perf_counter()
            br = _brute(words, q, tol)
            br_ms += (time.perf_counter() - t0) * 1000
            assert bk == br, f"BK-Tree khác vét cạn với {q!r}, tol={tol}"   # kiểm chứng
        n = len(queries)
        out.append({
            "tol": tol, "dictionary_size": len(words), "queries": n,
            "bktree_ms": round(bk_ms / n, 4),
            "bruteforce_ms": round(br_ms / n, 4),
            "speedup": round(br_ms / bk_ms, 2) if bk_ms else 0,
            "avg_nodes_visited": round(visited / n, 1),
            "visited_pct": round(100 * visited / n / len(words), 1),
        })
    return out


# ----------------------------------------------------------------------
def write_rows(rows: list[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def print_table(rows: list[dict]) -> None:
    cols = list(rows[0])
    width = {c: max(len(c), *(len(str(r[c])) for r in rows)) for c in cols}
    print("  ".join(c.ljust(width[c]) for c in cols))
    for r in rows:
        print("  ".join(str(r[c]).ljust(width[c]) for c in cols))


def make_charts(acc: list[dict], bench: list[dict], out_dir: Path) -> bool:
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return False
    out_dir.mkdir(parents=True, exist_ok=True)

    types = [r["error_type"] for r in acc]
    x = range(len(types))
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.bar([i - 0.2 for i in x], [r["top1_pct"] for r in acc], 0.4, label="Top-1")
    ax.bar([i + 0.2 for i in x], [r["top3_pct"] for r in acc], 0.4, label="Top-3")
    ax.set_xticks(list(x))
    ax.set_xticklabels(types, rotation=35, ha="right")
    ax.set_ylabel("Độ chính xác (%)")
    ax.set_ylim(0, 105)
    ax.set_title("Độ chính xác theo loại lỗi")
    ax.legend()
    fig.tight_layout()
    fig.savefig(out_dir / "accuracy_by_type.png", dpi=150)
    plt.close(fig)

    tols = [str(r["tol"]) for r in bench]
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.bar([i - 0.2 for i in range(len(tols))], [r["bruteforce_ms"] for r in bench], 0.4, label="Vét cạn")
    ax.bar([i + 0.2 for i in range(len(tols))], [r["bktree_ms"] for r in bench], 0.4, label="BK-Tree")
    ax.set_xticks(range(len(tols)))
    ax.set_xticklabels(tols)
    ax.set_xlabel("Ngưỡng sai (tol)")
    ax.set_ylabel("Thời gian trung bình mỗi truy vấn (ms)")
    ax.set_title("BK-Tree so với vét cạn")
    ax.legend()
    fig.tight_layout()
    fig.savefig(out_dir / "bktree_vs_bruteforce.png", dpi=150)
    plt.close(fig)
    return True


def main() -> None:
    data_dir = Path(__file__).resolve().parent.parent / "data"
    sc = SpellChecker.from_json(data_dir / "word_freq.json")
    csv_path = data_dir / "spelling_errors.csv"
    if not csv_path.exists():
        syl = [s for s in sc.syllable_freq if s.isalpha() and len(s) >= 2]
        write_csv(generate(syl, vocabulary=sc.syllable_freq), csv_path)
    rows = read_csv(csv_path)

    print(f"Từ điển: {len(sc)} âm tiết | Bộ lỗi: {len(rows)} dòng\n")
    acc = evaluate_accuracy(sc, rows)
    print("== Độ chính xác ==")
    print_table(acc)

    rng = random.Random(0)
    queries = [r["wrong"] for r in rng.sample(rows, min(300, len(rows)))]
    bench = benchmark(sc, queries)
    print("\n== BK-Tree so với vét cạn ==")
    print_table(bench)

    write_rows(acc, data_dir / "eval_accuracy.csv")
    write_rows(bench, data_dir / "eval_benchmark.csv")
    if make_charts(acc, bench, data_dir / "charts"):
        print(f"\nĐã lưu biểu đồ vào {data_dir / 'charts'}")
    else:
        print("\n(Chưa vẽ biểu đồ: chạy  pip install matplotlib  rồi chạy lại.)")


if __name__ == "__main__":
    main()