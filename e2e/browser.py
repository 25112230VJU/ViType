"""Kiểm thử giao diện với Chromium và máy chủ ViType cục bộ.

Từ thư mục gốc, sau khi cài requirements.txt:
    python -m pip install pytest playwright
    python -m playwright install chromium
    python -m pytest -v e2e/browser.py
"""
import random
import socket
import threading
import time
import unicodedata

import pytest
import uvicorn
from playwright.sync_api import expect, sync_playwright

from service.main import app


@pytest.fixture(scope="module")
def site():
    host = "127.0.0.1"
    random.seed(34)
    config = uvicorn.Config(app, host=host, port=0, access_log=False, ws="none")
    server = uvicorn.Server(config)
    with socket.socket() as sock:
        sock.bind((host, 0))
        thread = threading.Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
        thread.start()
        try:
            deadline = time.monotonic() + 30
            while not server.started:
                if not thread.is_alive() or time.monotonic() > deadline:
                    pytest.fail("Không khởi động được ViType")
                time.sleep(0.05)
            with sync_playwright() as pw:
                browser = pw.chromium.launch()
                try:
                    yield browser, f"http://{host}:{sock.getsockname()[1]}"
                finally:
                    browser.close()
        finally:
            server.should_exit = True
            thread.join(timeout=10)


@pytest.fixture
def page(site):
    browser, url = site
    context = browser.new_context(permissions=["clipboard-read", "clipboard-write"])
    tab = context.new_page()
    errors = []
    tab.on("pageerror", lambda error: errors.append(str(error)))
    tab.set_default_timeout(10000)
    try:
        tab.goto(url)
        yield tab
        assert not errors, errors
    finally:
        context.close()


def navigate(page, mode):
    page.locator(f'.menu [data-mode="{mode}"]').click()


def start(page, mode, level):
    navigate(page, mode)
    if level != "medium":
        page.locator(".range").press({"easy": "Home", "hard": "End"}[level])
    with page.expect_response(f"**/api/game/{mode}/round?level={level}") as response:
        page.locator(".confirm").click()
    expect(page.locator("#game-answer")).to_be_editable()
    questions = response.value.json()["questions"]
    assert len(questions) == 10
    return questions


@pytest.mark.parametrize("mode,level", [("guess", "hard"), ("fill", "medium")])
def test_round_replay_and_history(page, mode, level):
    page.emulate_media(reduced_motion="reduce")
    questions = start(page, mode, level)
    points = 0
    field = page.locator("#game-answer")
    check = page.locator("#check-answer")
    check.click()
    expect(page.locator("#feedback-title")).to_contain_text("Chưa nhập")
    expect(field).to_be_editable()
    for index, item in enumerate(questions):
        expect(page.locator("#game-round-label")).to_have_text(f"Câu {index + 1} / 10")
        hint = page.locator("#game-hint")
        if index < 3:
            hint.click()
            expect(page.locator("#game-hint-panel")).to_be_visible()
        expect(hint).to_be_disabled()
        answer = item["answer"] if mode == "guess" else " ".join(item["answers"])
        if index < 7:
            # Kiểm tra cả chữ hoa, khoảng trắng và dấu tiếng Việt dạng tổ hợp.
            value = unicodedata.normalize("NFD", answer.upper().replace(" ", "   "))
            field.fill(f"  {value}  ")
        else:
            field.fill("đáp án không khớp")
        check.click()
        expect(check).to_be_disabled()
        expected = "Chính xác" if index < 7 else "Chưa đúng"
        expect(page.locator("#feedback-title")).to_contain_text(expected)
        updated = int(page.inner_text("#points-value"))
        if index < 7:
            assert 100 <= updated - points <= (125 if index < 3 else 150)
        else:
            assert updated == points
        points = updated
        page.locator("#next-question").click()

    for key, value in {"correct": "7", "wrong": "3", "accuracy": "70%",
                       "timeout": "0", "hints": "3/3"}.items():
        expect(page.locator("#result-" + key)).to_have_text(value)
    expect(page.locator("#game-score")).to_have_text("7/10")
    expect(page.locator("#result-total-points")).to_have_text(str(points))
    page.locator("#replay-game").click()
    expect(field).to_be_editable()
    expect(page.locator("#game-round-label")).to_have_text("Câu 1 / 10")
    expect(page.locator("#hint-count")).to_have_text("3/3")
    page.reload()
    navigate(page, "stats")
    select = page.locator("#stats-mode-filter")
    select.select_option(mode)
    expect(page.locator("#stats-total-games")).to_have_text("1")
    expect(page.locator("#stats-best-score")).to_have_text(str(points))
    expect(page.locator("#stats-accuracy")).to_have_text("70%")
    expect(page.locator("#history-table-body tr")).to_have_count(1)
    select.select_option("guess" if mode == "fill" else "fill")
    expect(page.locator("#stats-empty")).to_be_visible()
    page.locator("#stats-empty .stats-play-button").click()
    expect(page.locator(".menu .active")).to_have_attribute(
        "data-mode", "guess" if mode == "fill" else "fill")


def test_timeout_and_next_question(page):
    page.clock.install()
    page.reload()
    start(page, "fill", "easy")
    page.clock.fast_forward(61000)
    expect(page.locator("#feedback-title")).to_contain_text("Hết thời gian")
    expect(page.locator("#game-answer")).to_be_disabled()
    expect(page.locator("#game-hint")).to_be_disabled()
    page.locator("#next-question").click()
    expect(page.locator("#game-answer")).to_be_editable()


@pytest.mark.parametrize("failure", ["offline", "empty"])
def test_failed_round_can_retry(page, failure):
    def fail(route):
        if failure == "offline":
            route.abort()
        else:
            route.fulfill(json={"mode": "guess", "level": "medium", "questions": []})

    navigate(page, "guess")
    page.route("**/api/game/guess/round**", fail, times=1)
    page.locator(".confirm").click()
    expect(page.locator("#level-status")).to_contain_text("Chưa tải được")
    page.locator(".confirm").click()
    expect(page.locator("#game-answer")).to_be_editable()


@pytest.mark.parametrize("method,source,target", [
    ("telex", "Tooi đang hocj trên Google.", "Tôi đang học trên Google."),
    ("vni", "To6i d9ang hoc5 tie6ng1 Vie6t5.", "Tôi đang học tiếng Việt."),
])
def test_conversion_copy_and_undo(page, method, source, target):
    navigate(page, "editor")
    field = page.locator("#editor-input")
    field.fill(source)
    page.select_option("#input-method", method)
    page.click("#convert-text")
    expect(field).to_have_value(target)
    page.click("#editor-copy")
    expect(page.locator("#editor-copy")).to_contain_text("Đã sao chép")
    assert page.evaluate("navigator.clipboard.readText()") == target
    page.click("#editor-undo")
    expect(field).to_have_value(source)


def test_replace_and_ignore_after_emoji(page):
    navigate(page, "editor")
    field = page.locator("#editor-input")
    field.fill("😀 Tooi khoong hiêur gì heestt.")
    page.click("#check-spelling")
    expect(page.locator(".spelling-error")).to_have_count(4)
    for _ in range(3):
        page.locator(".replace-button").first.click()
    page.locator(".ignore-button").click()
    expect(field).to_have_value("😀 Tôi không hiểu gì heestt.")
    expect(page.locator(".spelling-error")).to_have_count(0)


def test_learn_selected_word(page):
    navigate(page, "editor")
    field = page.locator("#editor-input")
    field.fill("vitypethunghiem")
    field.press("ControlOrMeta+a")
    page.click("#editor-learn")
    expect(page.locator("#editor-status")).to_contain_text("Đã học thành công")
    field.fill("vitypethungh")
    expect(page.locator("#word-suggestions")).to_contain_text("vitypethunghiem")


@pytest.mark.parametrize("width,height", [(390, 844), (768, 1024), (1366, 768)])
def test_navigation_and_width(page, width, height):
    page.set_viewport_size({"width": width, "height": height})
    for mode, screen in [("guess", "level-selector"), ("fill", "level-selector"),
                         ("editor", "editor-screen"), ("stats", "stats-screen"),
                         ("home", "home-screen")]:
        navigate(page, mode)
        expect(page.locator("#" + screen)).to_be_visible()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), mode


def test_fill_wrong_tone_and_missing_word(page):
    # Cố định đề để tách lỗi dấu thanh khỏi lỗi thiếu từ.
    answers = ["nhớ nguồn", "trồng cây", "nên kim", "thì sáng", "thì đen",
               "học văn", "học lễ", "gần nhà", "đỡ đần", "giữ gìn"]
    questions = [{"id": i, "question": "___ ___", "answers": answer.split(),
                  "full_text": answer} for i, answer in enumerate(answers, 1)]
    page.route("**/api/game/fill/round**", lambda route: route.fulfill(
        json={"mode": "fill", "level": "medium", "questions": questions}))
    start(page, "fill", "medium")
    field = page.locator("#game-answer")
    for value in ["nhờ nguồn", "trồng"]:
        field.fill(value)
        field.press("Enter")
        expect(page.locator("#feedback-title")).to_contain_text("Chưa đúng")
        expect(page.locator("#points-value")).to_have_text("0")
        page.click("#next-question")


def test_algorithm_charts(page):
    navigate(page, "stats")
    with page.expect_response("**/api/stats/spelling", timeout=30000) as response:
        page.click('[data-stats="algorithm"]')
    data = response.value.json()
    count = data["summary"]["error_types"]
    assert count > 0
    # Hàng trục phần trăm cũng dùng lớp algo-accuracy-row.
    chart = page.locator("#algo-accuracy-chart")
    expect(chart.locator(".algo-error-label")).to_have_count(count, timeout=30000)
    expect(page.locator("#algo-tree-unit")).to_have_text("nút")
    page.click('[data-tree-metric="time"]')
    expect(page.locator("#algo-tree-unit")).to_contain_text("ms")
    distance = page.locator('[data-distance="3"]')
    distance.click()
    expect(distance).to_have_attribute("aria-pressed", "true")
    page.select_option("#algo-accuracy-sort", "improvement")
    bars = chart.locator(".algo-track-fill")
    expect(bars).to_have_count(count * 2)
    widths = bars.evaluate_all("bars => bars.map(bar => parseFloat(bar.style.width))")
    ordered = sorted(data["accuracy"], key=lambda row: row["top3_pct"] - row["top1_pct"],
                     reverse=True)
    expected = [row[key] for row in ordered for key in ("top1_pct", "top3_pct")]
    assert widths == pytest.approx(expected)
