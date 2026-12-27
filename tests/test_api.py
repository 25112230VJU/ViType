"""Kiểm thử tích hợp HTTP cho ViType. Chạy từ thư mục gốc bằng python -m pytest -q tests/test_api.py."""
import json
import random
import socket
import threading
import time
import unicodedata
from http.client import HTTPConnection

import pytest
import uvicorn

from core import word_suggestion
from service import main


@pytest.fixture(scope="module")
def api():
    """Dùng cổng trống trên máy cục bộ, độc lập với web đang chạy ở cổng 8000."""
    host = "127.0.0.1"
    config = uvicorn.Config(main.app, host=host, port=0, log_config=None,
                            access_log=False, ws="none", loop="asyncio")
    server = uvicorn.Server(config)
    with socket.socket() as sock:
        sock.bind((host, 0))
        port = sock.getsockname()[1]
        thread = threading.Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
        thread.start()
        try:
            deadline = time.monotonic() + 15
            while not server.started:
                if not thread.is_alive() or time.monotonic() > deadline:
                    pytest.fail("Không khởi động được máy chủ kiểm thử")
                time.sleep(0.02)

            def request(path, payload=None, status=200):
                conn = HTTPConnection(host, port, timeout=30)
                try:
                    body = None if payload is None else json.dumps(payload).encode()
                    conn.request("GET" if body is None else "POST", path, body,
                                 {"Content-Type": "application/json"})
                    response = conn.getresponse()
                    raw = response.read().decode("utf-8")
                    assert response.status == status, (path, response.status, raw[:250])
                    return raw if path == "/" else json.loads(raw)
                finally:
                    conn.close()

            yield request
        finally:
            server.should_exit = True
            thread.join(timeout=10)
            assert not thread.is_alive(), "Máy chủ kiểm thử chưa dừng"


@pytest.fixture
def fixed_random():
    state = random.getstate()
    random.seed(34)
    try:
        yield
    finally:
        random.setstate(state)


def test_home_and_health(api):
    assert 'id="home-screen"' in api("/")
    assert api("/api/health")["status"] == "ok"


def test_prefix(api):
    words = api("/api/suggest", {"prefix": " học ", "top_k": 3})["suggestions"]
    assert 0 < len(words) <= 3
    assert all(w.startswith("học") for w in words)


def test_learn_and_predict(api, monkeypatch):
    # Dùng bộ dữ liệu riêng để tránh thay đổi từ điển của các bài kiểm thử khác.
    engine_type = word_suggestion.ViTypeSuggestionEngine
    monkeypatch.setattr(engine_type, "load_all", lambda self: None)
    monkeypatch.setattr(main, "engine", engine_type())
    assert api("/api/suggest", {"prefix": "học"})["suggestions"] == []
    learned = api("/api/learn", {"phrase": "  học   tập "})
    assert learned["success"] and learned["phrase"] == "học tập"
    assert api("/api/suggest", {"prefix": "hoc"})["suggestions"] == ["học tập"]
    assert api("/api/predict", {"last_word": "học"})["suggestions"] == ["tập"]


@pytest.mark.parametrize("mode,source,target", [
    ("telex", "Tooi đang hocj trên Google và Windows.", "Tôi đang học trên Google và Windows."),
    ("vni", "To6i d9ang hoc5 tie6ng1 Vie6t5.", "Tôi đang học tiếng Việt."),
    ("telex", "Tôi đang học.", "Tôi đang học."),
])
def test_convert(api, mode, source, target):
    result = api("/api/convert", {"mode": mode, "text": source})
    assert result["original"] == source
    assert result["converted"] == target
    assert result["changed"] == (source != target)
    assert unicodedata.is_normalized("NFC", result["converted"])


def test_spelling_offsets(api):
    # JavaScript tính chỉ số theo đơn vị UTF-16. Emoji đứng đầu chiếm hai đơn vị.
    text = "😀 Tooi khoong hiêur gì heestt."
    result = api("/api/spell-check", {"text": text})
    errors = result["errors"]
    assert result["total_errors"] == len(errors) == 4
    assert [e["original"] for e in errors] == ["Tooi", "khoong", "hiêur", "heestt"]
    raw = text.encode("utf-16-le")
    for issue in reversed(errors):
        a, b = 2 * issue["start"], 2 * issue["end"]
        assert raw[a:b].decode("utf-16-le") == issue["original"]
        raw = raw[:a] + issue["suggestions"][0].encode("utf-16-le") + raw[b:]
    assert raw.decode("utf-16-le") == "😀 Tôi không hiểu gì hết."


@pytest.mark.parametrize("text", ["   ", "Chiềng Khoong", "Tôi không hiểu gì hết."])
def test_no_spelling_error(api, text):
    result = api("/api/spell-check", {"text": text})
    assert result["errors"] == [] and result["total_errors"] == 0


def assert_fill(question, level):
    answers = question["answers"]
    blanks = {"easy": (1,), "medium": (2, 3), "hard": (4, 5)}
    assert len(answers) in blanks[level]
    words = question["question"].split()
    assert words.count("___") == len(answers)
    missing = iter(answers)
    restored = [next(missing) if w == "___" else w for w in words]
    assert restored == question["full_text"].split()


def test_single_fill(api, fixed_random):
    question = api("/api/game/fill?level=easy")
    assert question["level"] == "easy"
    assert_fill(question, "easy")


@pytest.mark.parametrize("mode", ["guess", "fill"])
@pytest.mark.parametrize("level", ["easy", "medium", "hard"])
def test_round(api, fixed_random, mode, level):
    result = api(f"/api/game/{mode}/round?level={level}")
    assert (result["mode"], result["level"]) == (mode, level)
    questions = result["questions"]
    assert result["total"] == len(questions) == 10
    assert len({q["id"] for q in questions}) == 10
    key = "answer" if mode == "guess" else "full_text"
    assert len({q[key].casefold().strip(".,!?;: ") for q in questions}) == 10
    if mode == "guess":
        assert len({q["question"].casefold() for q in questions}) == 10
    for q in questions:
        assert q["question"].strip()
        words = q[key].split()
        count = sum(any(c.isalpha() for c in w) for w in words)
        assert 1 <= count <= 16
        if mode == "fill":
            assert count == len(words)
            assert_fill(q, level)


@pytest.mark.parametrize("mode", ["guess", "fill"])
def test_length_boundary(api, fixed_random, monkeypatch, mode):
    # Đúng 10 câu hợp lệ, một câu 17 từ và một bản trùng.
    sample = [{"level": "advanced", "text": "từ " * 15 + letter, "meaning": "ý " + letter}
              for letter in "abcdefghij"]
    extra = dict(sample[0], text="từ " * 16 + "k", meaning="ý k")
    monkeypatch.setattr(main.engine, "idioms", sample + [extra, dict(sample[0], meaning="ý khác")])
    path = f"/api/game/{mode}/round?level=hard"
    key = "answer" if mode == "guess" else "full_text"
    assert {q[key] for q in api(path)["questions"]} == {q["text"] for q in sample}
    monkeypatch.setattr(main.engine, "idioms", sample[:9] + [extra])
    assert api(path, status=400)["detail"]


@pytest.mark.parametrize("path,payload,status", [
    ("/api/learn", {"phrase": "123!!!"}, 400),
    ("/api/suggest", {"prefix": "học", "top_k": 6}, 422),
    ("/api/predict", {"last_word": "học", "top_k": 0}, 422),
    ("/api/convert", {"mode": "abc", "text": "test"}, 422),
    ("/api/spell-check", {"text": "a" * 5001}, 422),
    ("/api/game/guess/round?level=unknown", None, 422),
    ("/api/game/fill/round?level=unknown", None, 422),
])
def test_invalid_input(api, path, payload, status):
    assert api(path, payload, status)["detail"]


def test_tree_stats(api, monkeypatch):
    # Lần đầu khởi động thử, sau đó 31 lần đo có trung vị biết trước.
    times = iter([999] + list(range(1, 32)))
    def measure():
        n = next(times)
        return dict(total_entries=10, trie_nodes=20, radix_nodes=15,
                    node_reduction_pct=25, trie_query_ms=n, radix_query_ms=2*n)
    monkeypatch.setattr(main.engine, "benchmark_trees", measure)
    result = api("/api/stats/trees")
    assert result["measurement_method"] == "median"
    assert result["repetitions"] == 31 and next(times, None) is None
    assert (result["trie_query_ms"], result["radix_query_ms"]) == (16, 32)


def test_spelling_stats(api):
    result = api("/api/stats/spelling")
    summary, rows = result["summary"], result["accuracy"]
    assert summary["error_types"] == len(rows) == len({r["error_type"] for r in rows})
    assert summary["total_samples"] == sum(r["n"] for r in rows) > 0
    assert all(0 <= r["top1_pct"] <= r["top3_pct"] <= 100 for r in rows)
    for field in ("top1_pct", "top3_pct"):
        weighted = sum(r[field]*r["n"] for r in rows) / summary["total_samples"]
        assert summary[field] == pytest.approx(weighted, abs=0.11)
    assert {r["tol"] for r in result["benchmark"]} == {1, 2, 3}


def test_missing_statistics(api, monkeypatch, tmp_path):
    monkeypatch.setattr(main, "BASE_DIR", tmp_path)
    assert api("/api/stats/spelling", status=404)["detail"]


@pytest.mark.parametrize("endpoint,key", [("suggest", "prefix"), ("predict", "last_word")])
def test_blank_query(api, endpoint, key):
    assert api("/api/" + endpoint, {key: "  "}) == {key: "", "suggestions": []}


def test_unknown_word_and_uppercase(api):
    assert api("/api/predict", {"last_word": "zzzzvitestzzzz"})["suggestions"] == []
    errors = api("/api/spell-check", {"text": "TOOI"})["errors"]
    assert len(errors) == 1 and errors[0]["suggestions"][0] == "TÔI"


def test_tree_stats_on_small_dictionary(api, tmp_path, monkeypatch):
    # Hai cây đọc cùng một từ điển thử chứa cả tiền tố chung và từ đơn.
    dictionary = tmp_path / "words.json"
    words = {"có": 9, "có thể": 5, "có lẽ": 2, "ăn cơm": 6, "học bài": 4, "học tập": 3}
    dictionary.write_text(json.dumps(words), encoding="utf-8")
    monkeypatch.setattr(word_suggestion, "WORD_FREQ_PATH", dictionary)
    local = word_suggestion.ViTypeSuggestionEngine()
    monkeypatch.setattr(main, "engine", local)
    result = api("/api/stats/trees")
    assert result["total_entries"] == len(words)
    assert result["trie_nodes"] == local.trie.node_count
    assert result["radix_nodes"] == local.radix.node_count
    assert result["trie_nodes"] > result["radix_nodes"] > 0
    assert result["trie_query_ms"] >= 0 and result["radix_query_ms"] >= 0
    assert local.trie.suggest("có") == local.radix.suggest("có") == ["có", "có thể", "có lẽ"]
