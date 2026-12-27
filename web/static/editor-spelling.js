(() => {
    "use strict";
    const byId = id => document.getElementById(id);
    const input = byId("editor-input");
    const check = byId("check-spelling");
    const layer = byId("editor-highlight");
    const results = byId("spelling-results");
    const summary = byId("review-summary");
    const mascot = byId("editor-mascot");
    const buttonText = check.textContent.trim();
    let snapshot = input.value;
    let issues = [];
    let ignored = 0;
    let pending = null;

    function element(tag, cls, label) {
        const node = document.createElement(tag);
        node.className = cls;
        if (label !== undefined) node.textContent = label;
        return node;
    }

    function action(label, cls, run) {
        const btn = element("button", cls, label);
        btn.type = "button";
        btn.addEventListener("click", run);
        return btn;
    }

    function syncScroll() {
        layer.scrollTop = input.scrollTop;
        layer.scrollLeft = input.scrollLeft;
    }

    // Đặt lớp gạch chân đúng theo vùng chữ, trừ thanh cuộn.
    function alignLayer() {
        const style = getComputedStyle(input);
        for (const prop of ["fontFamily", "fontSize", "fontStyle", "fontWeight",
            "lineHeight", "letterSpacing", "wordSpacing", "tabSize", "textAlign",
            "textIndent", "textTransform", "direction", "wordBreak", "whiteSpace",
            "overflowWrap", "paddingTop", "paddingLeft", "paddingRight", "paddingBottom"]) {
            layer.style[prop] = style[prop];
        }
        Object.assign(layer.style, {
            left: (input.offsetLeft + input.clientLeft) + "px",
            top: (input.offsetTop + input.clientTop) + "px",
            width: input.clientWidth + "px",
            height: input.clientHeight + "px"
        });
        syncScroll();
    }
    input.addEventListener("scroll", syncScroll, { passive: true });
    new ResizeObserver(alignLayer).observe(input);
    document.fonts.ready.then(alignLayer);

    function message(title, body, mood = "idle") {
        layer.replaceChildren();
        mascot.dataset.mood = mood;
        summary.textContent = title;
        const box = element("div", "review-empty");
        box.append(element("p", "", body));
        results.replaceChildren(box);
    }

    function finishRequest() {
        pending?.abort();
        pending = null;
        check.disabled = false;
        check.textContent = buttonText;
        results.removeAttribute("aria-busy");
    }

    function invalidate() {
        if (input.value === snapshot) return;
        finishRequest();
        snapshot = input.value;
        issues = [];
        ignored = 0;
        message("Mình cùng kiểm tra nhé!", snapshot.trim()
            ? "Nhấn Kiểm tra chính tả để xem gợi ý mới."
            : "Nhập văn bản để bắt đầu nhé!");
    }

    // editor.js cũng thay đổi văn bản bằng mã khi hoàn tác hoặc chèn từ.
    input.addEventListener("input", invalidate);
    input.addEventListener("compositionend", invalidate);
    input.addEventListener("select", invalidate);
    byId("editor-screen").addEventListener("click", () => queueMicrotask(invalidate));
    input.addEventListener("keydown", () => queueMicrotask(invalidate));
    input.addEventListener("keyup", invalidate);
    document.addEventListener("selectionchange", invalidate);

    function paint() {
        layer.replaceChildren();
        let pos = 0;
        for (const issue of issues) {
            layer.append(snapshot.slice(pos, issue.start),
                element("span", "spelling-error", issue.original));
            pos = issue.end;
        }
        layer.append(snapshot.slice(pos) + (snapshot.endsWith("\n") ? "\u200b" : ""));
        alignLayer();
    }

    function resolve(issue, replacement) {
        if (input.value !== snapshot || !issues.includes(issue)) {
            invalidate();
            return;
        }
        if (replacement === undefined) {
            ignored++;
            issues = issues.filter(x => x !== issue);
        } else {
            const delta = replacement.length - (issue.end - issue.start);
            if (input.maxLength >= 0 && snapshot.length + delta > input.maxLength) {
                summary.textContent = "Thay từ sẽ vượt giới hạn ký tự.";
                return;
            }
            input.setRangeText(replacement, issue.start, issue.end, "end");
            snapshot = input.value;
            issues = issues.filter(x => x !== issue);
            for (const x of issues) {
                if (x.start >= issue.end) {
                    x.start += delta;
                    x.end += delta;
                }
            }
            // Kích hoạt cơ chế lưu lịch sử, bộ đếm và gợi ý có sẵn.
            input.dispatchEvent(new Event("input", { bubbles: true }));
            byId("editor-status").textContent = "";
            input.focus({ preventScroll: true });
        }
        render();
    }

    function render() {
        if (!issues.length) {
            message(ignored ? "Đã xem hết gợi ý." : "Đã kiểm tra xong!",
                ignored ? "Bạn đã bỏ qua " + ignored + " lỗi trong lần kiểm tra này."
                        : "Không còn lỗi được đánh dấu.", "happy");
            return;
        }
        mascot.dataset.mood = issues.length >= 3 ? "worried" : "thinking";
        summary.textContent = "Có " + issues.length + " lỗi cần xem lại.";
        paint();
        const list = document.createDocumentFragment();
        for (const issue of issues) {
            const card = element("div", "error-item vt-card");
            const title = element("div", "error-words");
            const words = issue.suggestions;
            title.append(element("span", "wrong-word", issue.original));
            if (words.length) {
                title.append(element("span", "error-arrow", " → "),
                    element("span", "correct-word", words[0]));
            }
            card.append(title);
            if (words.length > 1) {
                const choices = element("div", "vt-choices");
                choices.append("Thay bằng ");
                for (const word of words.slice(1)) {
                    const alt = action(word, "vt-alt", () => resolve(issue, word));
                    alt.setAttribute("aria-label", "Thay " + issue.original + " bằng " + word);
                    choices.append(alt);
                }
                card.append(choices);
            } else if (!words.length) {
                card.append(element("p", "error-description", "Chưa tìm được từ thay thế."));
            }
            const actions = element("div", "error-actions");
            if (words.length) actions.append(action("Thay thế", "replace-button",
                () => resolve(issue, words[0])));
            actions.append(action("Bỏ qua", "ignore-button", () => resolve(issue)));
            card.append(actions);
            list.append(card);
        }
        results.replaceChildren(list);
    }

    async function checkText() {
        finishRequest();
        snapshot = input.value; // Không trim nội dung gửi đi vì sẽ làm lệch chỉ số.
        issues = [];
        ignored = 0;
        if (!snapshot.trim()) {
            message("Mình cùng kiểm tra nhé!", "Bạn nhập văn bản trước nhé!");
            input.focus();
            return;
        }
        const request = new AbortController();
        pending = request;
        const timeout = setTimeout(() => request.abort(), 30000);
        check.disabled = true;
        check.textContent = "Đang kiểm tra…";
        results.setAttribute("aria-busy", "true");
        message("Mình đang đọc nhé…", "Đang kiểm tra văn bản.", "checking");
        try {
            const response = await fetch("/api/spell-check", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ text: snapshot }),
                signal: request.signal
            });
            if (!response.ok) throw new Error("HTTP " + response.status);
            const data = await response.json();
            if (pending !== request) return;
            if (input.value !== snapshot) return invalidate();
            let end = 0;
            for (const x of data.errors) {
                if (!Number.isInteger(x.start) || !Number.isInteger(x.end) ||
                    x.start < end || x.end <= x.start || x.end > snapshot.length ||
                    snapshot.slice(x.start, x.end) !== x.original ||
                    !Array.isArray(x.suggestions)) throw new Error("Sai vị trí từ");
                end = x.end;
            }
            issues = data.errors;
            render();
            results.scrollTop = 0;
        } catch (err) {
            if (pending !== request) return;
            message("Chưa kiểm tra được.", request.signal.aborted
                ? "Máy chủ phản hồi quá lâu. Bạn thử lại nhé!"
                : "Hãy kiểm tra máy chủ ViType và thử lại.");
            console.error("ViType spell-check", err);
        } finally {
            clearTimeout(timeout);
            if (pending === request) finishRequest();
        }
    }
    check.addEventListener("click", checkText);
})();