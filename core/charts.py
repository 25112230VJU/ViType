"""Vẽ biểu đồ đánh giá thuật toán sửa lỗi chính tả (đọc từ các file CSV của evaluate.py).

Chạy (không cần chạy lại phép đo, chỉ vẽ lại từ CSV có sẵn):
    python -m core.charts               vẽ lại data/charts/*.png
    python -m core.charts --baseline    vẽ lại data/baseline/*_baseline.png

Hai kiểu dữ liệu cho biểu đồ độ chính xác (tự nhận biết theo tên cột):
  - bảng baseline: error_type, n, top1_pct, top3_pct, ...        -> 1 bộ cột
  - bảng so sánh : error_type, n, base_top1, new_top1, ...       -> baseline với cải tiến
"""
import csv
import sys
from pathlib import Path

# Tên loại lỗi hiển thị cho người đọc (khóa gốc giữ nguyên trong CSV).
TYPE_LABELS = {
    "delete": "Thiếu ký tự",
    "insert": "Thừa ký tự",
    "substitute_key": "Gõ nhầm phím kề",
    "transpose": "Đảo hai ký tự",
    "missing_diacritic": "Thiếu dấu mũ/móc",
    "missing_tone": "Thiếu dấu thanh",
    "wrong_tone": "Sai dấu thanh",
    "initial_confusion": "Nhầm phụ âm đầu",
    "final_confusion": "Nhầm âm cuối",
    "spelling_rule": "Sai quy tắc chính tả",
    "telex_raw": "Gõ Telex chưa chuyển",
    "ALL": "Toàn bộ",
}

# Bảng màu: xanh = đối tượng chính, xám = mốc so sánh (baseline / vét cạn).
BLUE = "#257de0"
BLUE_LIGHT = "#a9cdf5"
GRAY = "#b8b8b8"
TEXT = "#191919"
TEXT_2 = "#666666"
GRID = "#e8e8e8"


def vi_number(x: float, digits: int = 1) -> str:
    """12.5 -> '12,5' (dấu phẩy thập phân kiểu Việt Nam)."""
    return f"{x:.{digits}f}".replace(".", ",")


def label_of(error_type: str) -> str:
    return TYPE_LABELS.get(error_type, error_type)


def read_rows(path: Path) -> list[dict]:
    """Đọc CSV (utf-8-sig); ô nào là số thì đổi sang số."""
    with Path(path).open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        for k, v in r.items():
            try:
                r[k] = float(v)
            except (TypeError, ValueError):
                pass
    return rows


def _setup(plt):
    plt.rcParams.update({
        "font.family": "DejaVu Sans",          # có đủ chữ tiếng Việt
        "axes.edgecolor": "#c8c8c8",
        "axes.labelcolor": TEXT_2,
        "xtick.color": TEXT_2,
        "ytick.color": TEXT,
        "axes.spines.top": False,
        "axes.spines.right": False,
    })


def _order(rows: list[dict], sort_key: str):
    """Dòng 'ALL' tách riêng, các loại lỗi còn lại sắp theo sort_key giảm dần."""
    total = next((r for r in rows if r["error_type"] == "ALL"), None)
    types = sorted((r for r in rows if r["error_type"] != "ALL"),
                   key=lambda r: -r[sort_key])
    return total, types


def _positions(has_total: bool, count: int) -> list[float]:
    """Toạ độ y: dòng tổng ở trên cùng, chừa một khoảng trống rồi tới các loại lỗi."""
    start = 1.7 if has_total else 0.0
    return ([0.0] if has_total else []) + [start + i for i in range(count)]


def _axis_labels(ax, rows: list[dict], ys: list[float], n_total: int | None):
    ax.set_yticks(ys)
    names = []
    for r in rows:
        if r["error_type"] == "ALL":
            names.append(f"Toàn bộ ({int(n_total):,} lỗi)".replace(",", "."))
        else:
            names.append(label_of(r["error_type"]))
    ax.set_yticklabels(names, fontsize=10)
    for tick, r in zip(ax.get_yticklabels(), rows):
        if r["error_type"] == "ALL":
            tick.set_fontweight("bold")
    ax.invert_yaxis()
    ax.tick_params(axis="y", length=0)


def _style_x(ax, xmax: float):
    ax.set_xlim(0, xmax)
    ax.set_xticks(range(0, 101, 20))
    ax.xaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


# ----------------------------------------------------------------------
def accuracy_chart(acc: list[dict], path: Path, plt) -> None:
    """Một bộ cột: Top-1 (xanh đậm) và Top-3 (xanh nhạt) theo từng loại lỗi."""
    total, types = _order(acc, "top3_pct")
    rows = ([total] if total else []) + types
    ys = _positions(total is not None, len(types))

    fig, ax = plt.subplots(figsize=(10, 6.6))
    h = 0.36
    for r, y in zip(rows, ys):
        for dy, key, color in ((-h / 2 - 0.02, "top1_pct", BLUE),
                               (h / 2 + 0.02, "top3_pct", BLUE_LIGHT)):
            ax.barh(y + dy, r[key], h, color=color)
            ax.text(r[key] + 1, y + dy, vi_number(r[key]), va="center",
                    fontsize=9, color=TEXT, fontweight="bold" if r is total else "normal")
    if total:
        ax.axhline(0.85, color="#c8c8c8", linewidth=0.8)
    _axis_labels(ax, rows, ys, total["n"] if total else None)
    _style_x(ax, 108)
    ax.set_xlabel("Độ chính xác (%)")
    ax.set_title("Độ chính xác gợi ý theo loại lỗi (baseline Levenshtein)",
                 loc="left", fontsize=13, color=TEXT, pad=26)
    ax.text(0, 1.02, "Top-1: gợi ý đầu tiên đúng.   Top-3: đáp án nằm trong 3 gợi ý đầu.",
            transform=ax.transAxes, fontsize=9, color=TEXT_2)
    handles = [plt.Rectangle((0, 0), 1, 1, color=BLUE), plt.Rectangle((0, 0), 1, 1, color=BLUE_LIGHT)]
    ax.legend(handles, ["Top-1", "Top-3"], loc="lower right", frameon=False)
    fig.tight_layout()
    fig.savefig(path, dpi=160, facecolor="white")
    plt.close(fig)


def compare_chart(comp: list[dict], path: Path, plt) -> None:
    """Hai ô (Top-1, Top-3): baseline (xám) so với bản cải tiến (xanh), ghi mức tăng."""
    total, types = _order(comp, "new_top3")
    rows = ([total] if total else []) + types
    ys = _positions(total is not None, len(types))

    fig, axes = plt.subplots(1, 2, figsize=(13, 6.6), sharey=True)
    h = 0.36
    for ax, (key, title) in zip(axes, (("top1", "Top-1"), ("top3", "Top-3"))):
        for r, y in zip(rows, ys):
            base, new = r["base_" + key], r["new_" + key]
            ax.barh(y - h / 2 - 0.02, base, h, color=GRAY)
            ax.barh(y + h / 2 + 0.02, new, h, color=BLUE)
            bold = "bold" if r is total else "normal"
            ax.text(base + 1, y - h / 2 - 0.02, vi_number(base), va="center",
                    fontsize=8.5, color=TEXT_2, fontweight=bold)
            gain = new - base
            sign = "+" if gain >= 0 else "−"
            ax.text(new + 1, y + h / 2 + 0.02,
                    f"{vi_number(new)}  ({sign}{vi_number(abs(gain))})", va="center",
                    fontsize=8.5, color=TEXT, fontweight=bold)
        if total:
            ax.axhline(0.85, color="#c8c8c8", linewidth=0.8)
        _style_x(ax, 125)
        ax.set_xlabel("Độ chính xác (%)")
        ax.set_title(title, loc="left", fontsize=12, color=TEXT)
    _axis_labels(axes[0], rows, ys, total["n"] if total else None)
    handles = [plt.Rectangle((0, 0), 1, 1, color=GRAY), plt.Rectangle((0, 0), 1, 1, color=BLUE)]
    axes[1].legend(handles, ["Baseline (Levenshtein)", "Cải tiến"], loc="lower right", frameon=False)
    fig.suptitle("Độ chính xác trước và sau khi cải tiến thuật toán", x=0.01, ha="left",
                 fontsize=13, color=TEXT)
    fig.tight_layout()
    fig.savefig(path, dpi=160, facecolor="white")
    plt.close(fig)


def benchmark_chart(bench: list[dict], path: Path, plt) -> None:
    """Thời gian mỗi truy vấn của vét cạn và BK-Tree; ghi tỉ lệ tăng tốc và % nút được duyệt."""
    fig, ax = plt.subplots(figsize=(8, 5.4))
    w = 0.36
    top = max(max(r["bruteforce_ms"], r["bktree_ms"]) for r in bench)
    for i, r in enumerate(bench):
        for dx, key, color in ((-w / 2 - 0.01, "bruteforce_ms", GRAY), (w / 2 + 0.01, "bktree_ms", BLUE)):
            ax.bar(i + dx, r[key], w, color=color)
            ax.text(i + dx, r[key] + top * 0.015, vi_number(r[key]), ha="center",
                    va="bottom", fontsize=9, color=TEXT)
        peak = max(r["bruteforce_ms"], r["bktree_ms"])
        ax.text(i, peak + top * 0.09, f"nhanh gấp {vi_number(r['speedup'])} lần",
                ha="center", fontsize=10, fontweight="bold", color=BLUE)
    ax.set_xticks(range(len(bench)))
    ax.set_xticklabels([f"Ngưỡng sai = {int(r['tol'])}\n(duyệt {vi_number(r['visited_pct'])}% số nút)"
                        for r in bench], fontsize=10)
    ax.set_ylim(0, top * 1.25)
    ax.set_ylabel("Thời gian trung bình mỗi truy vấn (ms)")
    ax.yaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(axis="x", length=0)
    size = int(bench[0]["dictionary_size"]) if "dictionary_size" in bench[0] else None
    queries = int(bench[0]["queries"]) if "queries" in bench[0] else None
    sub = "Ngưỡng càng lớn thì càng ít nhánh bị cắt, BK-Tree càng mất lợi thế."
    if size and queries:
        sub = f"Từ điển {size:,} âm tiết, {queries} truy vấn. ".replace(",", ".") + sub
    ax.set_title("BK-Tree so với tìm vét cạn", loc="left", fontsize=13, color=TEXT, pad=26)
    ax.text(0, 1.02, sub, transform=ax.transAxes, fontsize=9, color=TEXT_2)
    handles = [plt.Rectangle((0, 0), 1, 1, color=GRAY), plt.Rectangle((0, 0), 1, 1, color=BLUE)]
    ax.legend(handles, ["Vét cạn", "BK-Tree"], loc="upper left", frameon=False)
    fig.tight_layout()
    fig.savefig(path, dpi=160, facecolor="white")
    plt.close(fig)


def make_charts(acc: list[dict], bench: list[dict], out_dir: Path, suffix: str = "") -> bool:
    """Vẽ 2 ảnh vào out_dir. Trả False nếu chưa cài matplotlib."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return False
    _setup(plt)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    if "base_top1" in acc[0]:
        compare_chart(acc, out_dir / f"accuracy_by_type{suffix}.png", plt)
    else:
        accuracy_chart(acc, out_dir / f"accuracy_by_type{suffix}.png", plt)
    benchmark_chart(bench, out_dir / f"bktree_vs_bruteforce{suffix}.png", plt)
    return True


def main(argv: list[str] | None = None) -> None:
    argv = sys.argv[1:] if argv is None else argv
    data = Path(__file__).resolve().parent.parent / "data"
    if "--baseline" in argv:
        folder, suffix = data / "baseline", "_baseline"
        acc = read_rows(folder / "eval_accuracy_baseline.csv")
        bench = read_rows(folder / "eval_benchmark_baseline.csv")
    else:
        folder, suffix = data / "charts", ""
        compare = data / "eval_compare.csv"
        acc = read_rows(compare if compare.exists() else data / "eval_accuracy.csv")
        bench = read_rows(data / "eval_benchmark.csv")
    if make_charts(acc, bench, folder, suffix):
        print(f"Đã lưu biểu đồ vào {folder}")
    else:
        print("Chưa cài matplotlib: chạy  pip install matplotlib  rồi chạy lại.")


if __name__ == "__main__":
    main()