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