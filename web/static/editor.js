// ========================================
// VITYPE - SOẠN THẢO TỰ DO
// ========================================

// Lấy các thành phần giao diện

const editorInput =
    document.getElementById("editor-input");

const editorCount =
    document.getElementById("editor-count");

const editorStatus =
    document.getElementById("editor-status");

const editorMascot =
    document.getElementById("editor-mascot");


// ========================================
// ĐẾM SỐ TỪ VÀ KÝ TỰ
// ========================================

// Độ phức tạp thời gian: O(n)
// n là độ dài văn bản đầu vào

function updateEditorCount() {

    const text = editorInput.value;

    // Chuẩn hóa Unicode tiếng Việt
    const normalizedText = text.normalize("NFC");

    // Đếm số ký tự, bao gồm khoảng trắng
    const characterCount =
        Array.from(normalizedText).length;

    // Tách các đơn vị gồm chữ cái hoặc chữ số
    const words =
        normalizedText.match(/[\p{L}\p{M}\p{N}]+/gu) || [];

    // Đếm số từ
    const wordCount = words.length;

    // Cập nhật giao diện
    editorCount.textContent =
        `${wordCount} từ · ${characterCount} ký tự`;
}


// Cập nhật mỗi khi người dùng nhập văn bản

editorInput.addEventListener("input", () => {

    updateEditorCount();

});


// Khởi tạo bộ đếm khi mở website

updateEditorCount();
// ========================================
// CHỨC NĂNG THỬ CÂU MẪU
// ========================================

const editorExampleButton =
    document.getElementById("editor-example");

// Danh sách câu mẫu có lỗi chính tả

const editorExamples = [

    "Tôi đi họcc ở trường.",

    "Hôm nay là một ngày tuyệt vờii.",

    "Chúc bạn ngủ ngonn.",

    "Toi di hoc o truong.",

    "Tiếng Việt rất phong phú và đa dạng."

];

// Vị trí câu mẫu hiện tại

let exampleIndex = 0;

// Lưu câu mẫu vừa hiển thị

let lastExample = "";


// Xử lý khi nhấn nút Thử câu mẫu

editorExampleButton.addEventListener("click", () => {

    const currentText = editorInput.value;

    // Kiểm tra người dùng có đang viết dở không

    if (
        currentText.trim() !== "" &&
        currentText !== lastExample
    ) {

        const confirmed = window.confirm(
            "Bạn có muốn thay thế văn bản hiện tại bằng câu mẫu không?"
        );

        if (!confirmed) {
            return;
        }
    }

    // Lấy câu mẫu

    const example = editorExamples[exampleIndex];

    // Hiển thị vào ô nhập

    editorInput.value = example;

    // Lưu lịch sử để có thể hoàn tác

    saveEditorHistory();

    editorStatus.textContent = "";

    // Lưu câu mẫu vừa sử dụng

    lastExample = example;

    // Cập nhật gợi ý từ

    updateWordSuggestions();

    // Cập nhật bộ đếm

    updateEditorCount();

    // Đưa con trỏ về ô nhập

    editorInput.focus();

    // Chuyển sang câu mẫu tiếp theo

    exampleIndex =
        (exampleIndex + 1) % editorExamples.length;

});
// ========================================
// CHỨC NĂNG SAO CHÉP VĂN BẢN
// ========================================

const editorCopyButton =
    document.getElementById("editor-copy");

let copyTimer;

editorCopyButton.addEventListener("click", async () => {

    const text = editorInput.value;

    // Kiểm tra nội dung trống

    if (text.trim() === "") {

        editorStatus.textContent =
            "Bạn chưa nhập nội dung để sao chép.";

        editorInput.focus();

        return;
    }

    try {

        // Sao chép văn bản vào clipboard

        await navigator.clipboard.writeText(text);

        // Xóa thông báo cũ

        editorStatus.textContent = "";

        // Thay đổi trạng thái nút

        editorCopyButton.textContent =
            "✓ Đã sao chép";

        editorCopyButton.classList.add("copied");

        // Hủy bộ đếm thời gian trước đó

        clearTimeout(copyTimer);

        // Trở về trạng thái ban đầu sau 2 giây

        copyTimer = setTimeout(() => {

            editorCopyButton.textContent =
                "Sao chép";

            editorCopyButton.classList.remove("copied");

        }, 2000);

    } catch (error) {

        // Nếu trình duyệt không cho phép sao chép

        editorInput.focus();

        editorInput.select();

        editorStatus.textContent =
            "Vui lòng nhấn Ctrl + C để sao chép.";

    }

});

// Xóa thông báo khi người dùng tiếp tục nhập

editorInput.addEventListener("input", () => {

    editorStatus.textContent = "";

});
// ========================================
// CHỨC NĂNG HOÀN TÁC - STACK (LIFO)
// ========================================

const editorUndoButton =
    document.getElementById("editor-undo");

// Ngăn xếp lưu lịch sử văn bản

const undoStack = [];

// Giới hạn số trạng thái được lưu

const MAX_HISTORY = 50;

// Nội dung trước khi thay đổi

let previousText = editorInput.value;


// Cập nhật trạng thái nút Hoàn tác

function updateUndoButton() {

    editorUndoButton.disabled =
        undoStack.length === 0;

}


// Lưu trạng thái văn bản trước đó

function saveEditorHistory() {

    const currentText = editorInput.value;

    // Không lưu nếu nội dung không thay đổi

    if (currentText === previousText) {
        return;
    }

    // Đưa trạng thái cũ vào ngăn xếp

    undoStack.push(previousText);

    // Loại bỏ trạng thái cũ nhất nếu vượt giới hạn

    if (undoStack.length > MAX_HISTORY) {

        undoStack.shift();

    }

    // Cập nhật nội dung hiện tại

    previousText = currentText;

    updateUndoButton();

}


// Thực hiện hoàn tác

function undoEditor() {

    // Kiểm tra ngăn xếp có rỗng không

    if (undoStack.length === 0) {
        return;
    }

    // Lấy trạng thái được lưu gần nhất

    const restoredText = undoStack.pop();

    // Khôi phục nội dung

    editorInput.value = restoredText;

    previousText = restoredText;

    // Cập nhật lại giao diện

    updateEditorCount();

    updateUndoButton();

    updateWordSuggestions();

    editorStatus.textContent = "";

    // Đưa con trỏ về cuối văn bản

    editorInput.focus();

    editorInput.setSelectionRange(
        restoredText.length,
        restoredText.length
    );

}


// Lưu lịch sử khi người dùng nhập văn bản

editorInput.addEventListener("input", event => {

    if (!event.isComposing) {

        saveEditorHistory();

    }

});


// Lưu sau khi hoàn thành thao tác gõ tổ hợp

editorInput.addEventListener(
    "compositionend",
    saveEditorHistory
);


// Xử lý khi nhấn nút Hoàn tác

editorUndoButton.addEventListener(
    "click",
    undoEditor
);


// Hỗ trợ phím tắt Ctrl + Z

editorInput.addEventListener("keydown", event => {

    if (
        event.ctrlKey &&
        !event.shiftKey &&
        event.key.toLowerCase() === "z" &&
        !event.isComposing
    ) {

        event.preventDefault();

        undoEditor();

    }

});


// Khởi tạo trạng thái nút

updateUndoButton();
// ========================================
// GỢI Ý TỪ THEO THỜI GIAN THỰC
// ========================================

// Khu vực hiển thị các từ gợi ý

const wordSuggestions =
    document.getElementById("word-suggestions");

// Bộ đếm thời gian chờ

let suggestionTimer;

// Quản lý thứ tự các yêu cầu gửi đến API

let suggestionRequestId = 0;


// Hiển thị thông báo trên thanh gợi ý

function showSuggestionMessage(message) {

    wordSuggestions.replaceChildren();

    const placeholder = document.createElement("span");

    placeholder.className = "suggestion-placeholder";

    placeholder.textContent = message;

    wordSuggestions.appendChild(placeholder);

}


// Lấy phần từ đang nhập trước con trỏ

function getCurrentPrefix() {

    const cursorPosition = editorInput.selectionStart;

    const textBeforeCursor =
        editorInput.value.slice(0, cursorPosition);

    const match =
        textBeforeCursor.match(/[\p{L}\p{M}]+$/u);

    return match ? match[0] : "";

}


// Hiển thị danh sách từ gợi ý

function displayWordSuggestions(suggestions, isPrediction = false) {

    // Xóa gợi ý cũ

    wordSuggestions.replaceChildren();

    // Không tìm thấy từ phù hợp

    if (suggestions.length === 0) {

        showSuggestionMessage(
            "Chưa tìm thấy từ gợi ý phù hợp."
        );

        return;
    }

    // Tạo nút cho từng từ gợi ý

    suggestions.forEach(word => {

        const button = document.createElement("button");

        button.type = "button";

        button.textContent = word;

        button.className = "suggestion-word";

// Ghi nhận phiên bản gợi ý hiện tại

const requestAtRender = suggestionRequestId;

// Giữ vị trí con trỏ khi bấm chuột

button.addEventListener("mousedown", event => {

    event.preventDefault();

});

// Xử lý khi người dùng chọn từ

button.addEventListener("click", () => {

    if (requestAtRender === suggestionRequestId) {

        insertSuggestedWord(word, isPrediction);

    }

});

wordSuggestions.appendChild(button);

    });

}


// Gửi yêu cầu đến FastAPI

async function fetchWordSuggestions(prefix, requestId) {

    try {

        const response = await fetch("/api/suggest", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({

                prefix: prefix,
                top_k: 5

            })

        });

        // Kiểm tra phản hồi từ máy chủ

        if (!response.ok) {

            throw new Error("Không thể lấy gợi ý từ.");

        }

        const data = await response.json();

        // Bỏ qua kết quả cũ nếu người dùng đã nhập tiếp

        if (requestId !== suggestionRequestId) {
            return;
        }

        // Hiển thị kết quả

        displayWordSuggestions(data.suggestions);

    } catch (error) {

        if (requestId !== suggestionRequestId) {
            return;
        }

        console.error(error);

        showSuggestionMessage(
            "Không thể kết nối dịch vụ gợi ý từ."
        );

    }

}


// Cập nhật gợi ý khi nội dung thay đổi

// Cập nhật gợi ý theo nội dung đang nhập

function updateWordSuggestions() {

    clearTimeout(suggestionTimer);

    const requestId = ++suggestionRequestId;

    const prefix = getCurrentPrefix();

    const previousWord = getPreviousWord();

    // Trường hợp 1: Đang nhập một từ
    // Sử dụng thuật toán Trie

    if (prefix && prefix.length <= 100) {

        suggestionTimer = setTimeout(() => {

            fetchWordSuggestions(
                prefix,
                requestId
            );

        }, 200);

        return;
    }

    // Trường hợp 2: Vừa nhập dấu cách
    // Sử dụng mô hình Bigram

    if (previousWord && previousWord.length <= 100) {

        suggestionTimer = setTimeout(() => {

            fetchNextWordSuggestions(
                previousWord,
                requestId
            );

        }, 200);

        return;
    }

    // Trường hợp 3: Không có dữ liệu phù hợp

    showSuggestionMessage(
        "Gợi ý sẽ xuất hiện khi bạn nhập..."
    );

}


// Theo dõi thao tác nhập văn bản

editorInput.addEventListener("input", event => {

    if (!event.isComposing) {

        updateWordSuggestions();

    }

});


// Cập nhật khi hoàn thành gõ tiếng Việt

editorInput.addEventListener(
    "compositionend",
    updateWordSuggestions
);


// Cập nhật khi người dùng di chuyển con trỏ

editorInput.addEventListener(
    "click",
    updateWordSuggestions
);
// ========================================
// CHÈN TỪ GỢI Ý VÀO VĂN BẢN
// ========================================

// ========================================
// CHÈN TỪ GỢI Ý TRIE VÀ BIGRAM
// ========================================

function insertSuggestedWord(word, isPrediction = false) {

    const text = editorInput.value;

    const cursorPosition =
        editorInput.selectionStart;

    let start;
    let end;

    let selectedWord = word;

    // Trường hợp 1: Dự đoán bằng Bigram

    if (isPrediction) {

        // Kiểm tra còn từ đứng trước dấu cách

        if (!getPreviousWord()) {
            return;
        }

        // Chèn thêm từ tại vị trí con trỏ

        start = cursorPosition;
        end = cursorPosition;

        // Tránh dính vào từ phía sau

        if (/^[\p{L}\p{M}\p{N}]/u.test(
            text.slice(cursorPosition)
        )) {

            selectedWord += " ";

        }

    } else {

        // Trường hợp 2: Gợi ý bằng Trie

        const prefix = getCurrentPrefix();

        if (!prefix) {
            return;
        }

        start = cursorPosition - prefix.length;

        const remainingWord =
            text.slice(cursorPosition)
                .match(/^[\p{L}\p{M}]+/u);

        end =
            cursorPosition +
            (remainingWord
                ? remainingWord[0].length
                : 0);

        // Giữ chữ cái đầu viết hoa

        if (/^\p{Lu}/u.test(prefix)) {

            selectedWord =
                word.charAt(0).toUpperCase()
                + word.slice(1);

        }

    }

    // Kiểm tra giới hạn ký tự

    if (
        text.length - (end - start)
        + selectedWord.length > editorInput.maxLength
    ) {

        editorStatus.textContent =
            "Văn bản vượt quá giới hạn ký tự.";

        return;
    }

    // Chèn văn bản được chọn

    editorInput.setRangeText(
        selectedWord,
        start,
        end,
        "end"
    );

    // Lưu lịch sử hoàn tác

    saveEditorHistory();

    // Cập nhật bộ đếm

    updateEditorCount();

    // Xóa thông báo cũ

    editorStatus.textContent = "";

    // Hủy yêu cầu gợi ý cũ

    clearTimeout(suggestionTimer);

    suggestionRequestId++;

    // Đặt lại thanh gợi ý

    showSuggestionMessage(
        "Gợi ý sẽ xuất hiện khi bạn nhập..."
    );

    // Đưa con trỏ trở lại ô nhập

    editorInput.focus();

}
// ========================================
// DỰ ĐOÁN TỪ TIẾP THEO - BIGRAM
// ========================================

// Lấy từ đứng trước khoảng trắng

function getPreviousWord() {

    const cursorPosition =
        editorInput.selectionStart;

    const textBeforeCursor =
        editorInput.value.slice(0, cursorPosition);

    // Tìm từ cuối cùng trước dấu cách

    const match =
        textBeforeCursor.match(/([\p{L}\p{M}]+)[ \t]+$/u);

    return match ? match[1] : "";

}
// Gửi yêu cầu dự đoán từ tiếp theo

async function fetchNextWordSuggestions(
    lastWord,
    requestId
) {

    try {

        const response = await fetch("/api/predict", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({

                last_word: lastWord,
                top_k: 5

            })

        });

        if (!response.ok) {

            throw new Error(
                "Không thể dự đoán từ tiếp theo."
            );

        }

        const data = await response.json();

        // Bỏ qua kết quả cũ

        if (requestId !== suggestionRequestId) {
            return;
        }

        // Hiển thị kết quả Bigram

        displayWordSuggestions(
            data.suggestions,
            true
        );

    } catch (error) {

        if (requestId !== suggestionRequestId) {
            return;
        }

        console.error(error);

        showSuggestionMessage(
            "Không thể kết nối dịch vụ dự đoán từ."
        );

    }

}
// ==========================================
// HỌC TỪ MỚI - KIỂM TRA VĂN BẢN ĐƯỢC CHỌN
// ==========================================

const editorLearnButton = document.getElementById("editor-learn");

function getSelectedPhrase() {
    const start = editorInput.selectionStart;
    const end = editorInput.selectionEnd;

    return editorInput.value
        .slice(start, end)
        .trim()
        .replace(/\s+/g, " ");
}

function updateLearnButton() {
    const phrase = getSelectedPhrase();

    const isValid =
        phrase.length > 0 &&
        phrase.length <= 100 &&
        /\p{L}/u.test(phrase);

    editorLearnButton.disabled = !isValid;

    editorLearnButton.title = isValid
        ? "Học từ hoặc cụm từ đã chọn"
        : "Bôi đen từ hoặc cụm từ để học";
}

editorInput.addEventListener("select", updateLearnButton);
editorInput.addEventListener("input", updateLearnButton);
editorInput.addEventListener("click", updateLearnButton);
editorInput.addEventListener("keyup", updateLearnButton);

document.addEventListener("selectionchange", () => {
    if (document.activeElement === editorInput) {
        updateLearnButton();
    }
});

updateLearnButton();
// ==========================================
// GỬI YÊU CẦU HỌC TỪ MỚI
// ==========================================

let isLearning = false;

async function learnSelectedPhrase() {
    const phrase = getSelectedPhrase();

    if (isLearning || !phrase ||
        phrase.length > 100 || !/\p{L}/u.test(phrase)) {
        return;
    }

    isLearning = true;

    editorLearnButton.disabled = true;
    editorLearnButton.textContent = "Đang học...";
    editorStatus.textContent = "";

    try {
        const response = await fetch("/api/learn", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                phrase: phrase
            })
        });

        if (!response.ok) {
            throw new Error("Không thể học từ mới.");
        }

        const data = await response.json();

        if (!data.success) {
            throw new Error("Học từ mới thất bại.");
        }

        editorStatus.textContent =
            `Đã học thành công “${phrase}” ♡`;

        editorStatus.style.color = "#B8457B";
        celebrateNewWord();

        updateWordSuggestions();
s
    } catch (error) {
        editorStatus.textContent =
            "Chưa thể học từ mới. Vui lòng thử lại.";

        editorStatus.style.color = "#C44F65";

        console.error("Lỗi học từ mới:", error);

    } finally {
        isLearning = false;

        editorLearnButton.textContent = "＋ Học từ mới";

        updateLearnButton();
    }
}

editorLearnButton.addEventListener(
    "click",
    learnSelectedPhrase
);
// ==========================================
// BÉ MÈO VUI VẺ KHI HỌC ĐƯỢC TỪ MỚI
// ==========================================

// ==========================================
// ĐIỀU KHIỂN TƯ THẾ BÉ MÈO
// ==========================================

const catBookDown = editorMascot.querySelector(".pose-book-down");
const catJump = editorMascot.querySelector(".pose-jump");
const catSmile = editorMascot.querySelector(".pose-smile");

const catPoses = [catBookDown, catJump, catSmile];

let celebrationTimers = [];

// Chuyển đổi hình ảnh bé mèo
function showCatPose(pose = null) {
    catPoses.forEach(image => {
        image.hidden = image !== pose;
    });

    editorMascot.classList.toggle(
        "changing-pose",
        pose !== null
    );
}

// Đặt lịch chuyển động
function scheduleCelebration(callback, delay) {
    const timer = setTimeout(callback, delay);
    celebrationTimers.push(timer);
}

// Hủy hiệu ứng cũ
function resetCatCelebration() {
    celebrationTimers.forEach(timer => {
        clearTimeout(timer);
    });

    celebrationTimers = [];

    editorMascot.classList.remove("learn-happy");

    showCatPose();
}

// ==========================================
// ĂN MỪNG KHI HỌC ĐƯỢC TỪ MỚI
// ==========================================

function celebrateNewWord() {
    if (!editorMascot || catPoses.some(image => !image)) {
        return;
    }

    resetCatCelebration();

    // Kiểm tra cài đặt chuyển động
    if (
        editorMascot.dataset.motion !== "on" ||
        window.matchMedia("(prefers-reduced-motion: reduce)").matches
    ) {
        return;
    }

    // Không đổi tư thế nếu ảnh chưa tải thành công
    if (catPoses.some(image =>
        !image.complete || image.naturalWidth === 0
    )) {
        return;
    }

    // 0,2 giây: đặt sách xuống
    scheduleCelebration(() => {
        showCatPose(catBookDown);
    }, 200);

    // 0,6 giây: nhảy lần thứ nhất
    scheduleCelebration(() => {
        showCatPose(catJump);

        editorMascot.classList.add("learn-happy");
    }, 600);

    // 1,2 giây: chạm đất
    scheduleCelebration(() => {
        showCatPose(catBookDown);
    }, 1200);

    // 1,4 giây: nhảy lần hai và cười
    scheduleCelebration(() => {
        showCatPose(catSmile);
    }, 1400);

    // 2,1 giây: chuẩn bị cầm sách
    scheduleCelebration(() => {
        showCatPose(catBookDown);
    }, 2100);

    // 2,6 giây: trở lại đọc sách
    scheduleCelebration(() => {
        resetCatCelebration();
    }, 2600);
}
// ==========================================
// CHUYỂN ĐỔI KIỂU GÕ TELEX / VNI
// ==========================================

const inputMethodSelect =
    document.getElementById("input-method");

const convertTextButton =
    document.getElementById("convert-text");


// Thông báo kết quả chuyển đổi

const convertStatus = document.createElement("div");

convertStatus.id = "convert-status";
convertStatus.setAttribute("role", "status");
convertStatus.setAttribute("aria-live", "polite");

const convertContainer =
    document.getElementById("check-spelling").parentElement;

convertContainer.insertAdjacentElement(
    "afterend",
    convertStatus
);

let convertMessageTimer;

function showConvertMessage(message, isError = false) {

    clearTimeout(convertMessageTimer);

    convertStatus.textContent = message;

    convertStatus.style.color =
        isError ? "#C44F85" : "#27845A";

    convertStatus.style.fontSize = "14px";
    convertStatus.style.fontWeight = "500";

    convertMessageTimer = setTimeout(() => {
        convertStatus.textContent = "";
    }, 3500);
}


// Xử lý chuyển đổi văn bản

async function convertEditorText() {

    const originalText = editorInput.value;

    const start = editorInput.selectionStart;
    const end = editorInput.selectionEnd;

    const hasSelection = start !== end;

    // Nếu có bôi đen thì chỉ chuyển đổi phần được chọn

    const textToConvert = hasSelection
        ? originalText.slice(start, end)
        : originalText;

    const mode = inputMethodSelect.value;

    if (!textToConvert.trim()) {

        showConvertMessage(
            "Bạn hãy nhập văn bản trước nhé!",
            true
        );

        editorInput.focus();

        return;
    }

    if (textToConvert.length > 50000) {

        showConvertMessage(
            "Văn bản vượt quá 50.000 ký tự.",
            true
        );

        return;
    }

    const originalButtonText =
        convertTextButton.textContent;

    convertTextButton.disabled = true;
    convertTextButton.textContent = "Đang chuyển...";

    try {

        const response = await fetch("/api/convert", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                text: textToConvert,
                mode: mode
            })

        });

        if (!response.ok) {
            throw new Error("Không thể chuyển đổi.");
        }

        const data = await response.json();

        if (typeof data.converted !== "string") {
            throw new Error("Kết quả không hợp lệ.");
        }

        // Tránh ghi đè nếu người dùng vừa nhập thêm

        if (editorInput.value !== originalText) {

            showConvertMessage(
                "Văn bản đã thay đổi. Hãy thử lại nhé!",
                true
            );

            return;
        }

        if (data.converted === textToConvert) {

            showConvertMessage(
                "Không có nội dung cần chuyển đổi."
            );

            return;
        }

        // Ghép lại phần văn bản đã chuyển đổi

        const newText = hasSelection
            ? originalText.slice(0, start)
                + data.converted
                + originalText.slice(end)
            : data.converted;

        // Cập nhật nội dung soạn thảo

        editorInput.value = newText;

        // Kích hoạt các chức năng đang lắng nghe input
        // bao gồm lưu lịch sử, đếm từ và gợi ý

        editorInput.dispatchEvent(
            new Event("input", {
                bubbles: true
            })
        );

        // Khôi phục vị trí con trỏ

        editorInput.focus();

        if (hasSelection) {

            editorInput.setSelectionRange(
                start,
                start + data.converted.length
            );

        } else {

            editorInput.setSelectionRange(
                newText.length,
                newText.length
            );
        }

        const modeName =
            mode === "telex" ? "Telex" : "VNI";

        showConvertMessage(
            `Đã chuyển đổi ${modeName} thành công ♡`
        );

    } catch (error) {

        console.error(
            "Lỗi chuyển đổi kiểu gõ:",
            error
        );

        showConvertMessage(
            "Không thể chuyển đổi. Vui lòng thử lại!",
            true
        );

    } finally {

        convertTextButton.disabled = false;

        convertTextButton.textContent =
            originalButtonText;
    }
}


// Gắn sự kiện cho nút chuyển kiểu gõ

convertTextButton.addEventListener(
    "click",
    convertEditorText
);