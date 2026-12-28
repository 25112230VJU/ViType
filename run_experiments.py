"""Tái lập thực nghiệm từ thư mục gốc, giữ nguyên dữ liệu đã lưu của nhóm."""
import argparse
import cProfile
import csv
import json
import platform
import pstats
import random
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory, mkdtemp

from core.perf_stats import QUERIES, ROUNDS, per_query_median, summarize
from core.suggest import SpellChecker

ROOT = Path(__file__).resolve().parent


def compare(output):
    from core.word_suggestion import engine

    checker = SpellChecker.from_json(ROOT / "data/word_freq.json")
    with (ROOT / "data/spelling_errors.csv").open(encoding="utf-8-sig", newline="") as f:
        errors = [r["wrong"] for r in csv.DictReader(f)]
    queries = random.Random(0).sample(errors, QUERIES)
    prefixes = ["c", "ch", "h", "có", "ăn", "người", "uống", "lá"]
    rows = []

    def measure(label, func, items, rounds):
        values = per_query_median(func, items, rounds)
        result = summarize(label, values)
        result.update(queries=len(items), rounds=rounds, ge20_ms=sum(v >= 20 for v in values))
        print(result, flush=True)
        rows.append(result)

    index = checker.index
    if index is None:
        raise RuntimeError("Từ điển chưa hỗ trợ chỉ mục song song")
    checker.index = None
    before = [checker.suggest(q) for q in queries]
    measure("suggest_bk", checker.suggest, queries, ROUNDS)
    # Tách chi phí profiler khỏi thời gian báo cáo.
    profiler = cProfile.Profile()
    profiler.runcall(lambda: [checker.suggest(q) for q in queries])
    with (output / "profile.txt").open("w", encoding="utf-8") as f:
        pstats.Stats(profiler, stream=f).strip_dirs().sort_stats("tottime").print_stats(15)
    checker.index = index
    if before != [checker.suggest(q) for q in queries]:
        raise ValueError("Kết quả khác BK-Tree, dừng phép đo")
    measure("suggest_parallel", checker.suggest, queries, ROUNDS)
    for name, func in [("prefix", engine.suggest_words), ("trie", engine.trie.suggest),
                       ("radix", engine.radix.suggest)]:
        for prefix in prefixes:
            func(prefix, 5)
        measure(name, lambda p: func(p, 5), prefixes, 31)

    with (output / "comparison.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    info = dict(system=platform.platform(), cpu=platform.processor() or platform.machine(),
                python=platform.python_version(), seed=0, syllables=len(checker),
                dictionary=len(engine.word_freq), samples=len(errors), prefixes=prefixes)
    (output / "machine.json").write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--quick", action="store_true", help="Chỉ đo trước/sau, Trie và Radix")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    output = args.output or Path(mkdtemp(prefix="ViType-"))
    if args.output:
        output.mkdir(parents=True, exist_ok=False)
    print("Kết quả:", output.resolve(), flush=True)
    compare(output)
    if args.quick:
        return
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        shutil.copytree(ROOT / "core", work / "core", ignore=shutil.ignore_patterns("__pycache__"))
        data = work / "data"
        data.mkdir()
        for name in ("word_freq.json", "spelling_errors.csv"):
            shutil.copy2(ROOT / "data" / name, data / name)
        for module in ("core.evaluate", "core.perf_stats"):
            subprocess.run([sys.executable, "-X", "utf8", "-m", module], cwd=work, check=True)
        for name in ("eval_accuracy.csv", "eval_benchmark.csv", "perf_stats.csv"):
            shutil.copy2(data / name, output / name)
        shutil.copytree(data / "charts", output / "charts")


if __name__ == "__main__":
    main()
