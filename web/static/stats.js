// ==========================================
// VITYPE - ĐIỀU HƯỚNG TRANG THỐNG KÊ
// ==========================================

const statsScreen =
    document.getElementById("stats-screen");

const playerStats =
    document.getElementById("player-stats");

const algorithmStats =
    document.getElementById("algorithm-stats");

const statsTabs =
    document.querySelectorAll(".stats-tab");


// Chuyển đổi giữa hai tab
function switchStatsTab(tab) {

    playerStats.hidden = tab !== "player";

    algorithmStats.hidden = tab !== "algorithm";

    statsTabs.forEach(button => {

        const isActive =
            button.dataset.stats === tab;

        button.classList.toggle(
            "active",
            isActive
        );

        button.setAttribute(
            "aria-pressed",
            String(isActive)
        );
    });
}


// Xử lý sự kiện chuyển tab
statsTabs.forEach(button => {

    button.addEventListener("click", () => {

        switchStatsTab(button.dataset.stats);
    });
});


// Hiển thị và cập nhật trang thống kê
function openStatsScreen() {

    switchStatsTab("player");

    renderPlayerStats();
}
// ==========================================
// TÍNH TOÁN THỐNG KÊ NGƯỜI CHƠI
// ==========================================

function calculatePlayerStats(history) {

    let totalGames = 0;
    let bestScore = 0;

    let totalQuestions = 0;
    let totalCorrect = 0;
    let totalWrong = 0;
    let totalTimeout = 0;

    let totalDuration = 0;
    let totalHints = 0;

    // Duyệt danh sách lịch sử một lần
    for (const game of history) {

        if (!game || typeof game !== "object") {
            continue;
        }

        // Kiểm tra dữ liệu hợp lệ
        const values = [
            game.points,
            game.totalQuestions,
            game.correct,
            game.wrong,
            game.timeout,
            game.duration,
            game.hintsUsed
        ];

        if (!values.every(value =>
            Number.isFinite(value) && value >= 0
        )) {
            continue;
        }

        if (
            game.totalQuestions === 0 ||
            game.correct + game.wrong + game.timeout
                !== game.totalQuestions
        ) {
            continue;
        }

        totalGames++;

        // Tìm điểm cao nhất
        if (game.points > bestScore) {
            bestScore = game.points;
        }

        // Cộng dồn các thông số
        totalQuestions += game.totalQuestions;
        totalCorrect += game.correct;
        totalWrong += game.wrong;
        totalTimeout += game.timeout;

        totalDuration += game.duration;
        totalHints += game.hintsUsed;
    }

    // Tính tỷ lệ chính xác
    const accuracy = totalQuestions > 0
        ? Math.round(
            totalCorrect / totalQuestions * 100
        )
        : 0;

    return {
        totalGames,
        bestScore,
        totalQuestions,
        totalCorrect,
        totalWrong,
        totalTimeout,
        totalDuration,
        totalHints,
        accuracy
    };
}
// ==========================================
// HIỂN THỊ THỐNG KÊ NGƯỜI CHƠI
// ==========================================

function renderPlayerStats() {

    // Đọc toàn bộ lịch sử đã lưu
const allHistory = getGameHistory();

// Lấy chế độ đang được lựa chọn
const selectedMode = statsModeFilter.value;

// Lọc lịch sử theo chế độ
const history = filterGameHistory(
    allHistory,
    selectedMode
);

    // Tính toán thống kê
    const stats = calculatePlayerStats(history);
    // Hiển thị bảng lịch sử chơi
renderGameHistory(history);

    // Tổng số lượt chơi
    document.getElementById("stats-total-games")
        .textContent = stats.totalGames;

    // Điểm thưởng cao nhất
    document.getElementById("stats-best-score")
        .textContent =
            stats.bestScore.toLocaleString("vi-VN");

    // Độ chính xác
    document.getElementById("stats-accuracy")
        .textContent = stats.accuracy + "%";

    // Tổng thời gian trả lời
    document.getElementById("stats-total-time")
        .textContent =
            formatGameTime(stats.totalDuration);

    // Ẩn thông báo khi đã có lịch sử
    const emptyState =
        document.getElementById("stats-empty");

    emptyState.hidden = stats.totalGames > 0;

    // Điều khiển khu vực biểu đồ
const charts =
    document.getElementById("stats-charts");

charts.hidden = stats.totalGames === 0;

// Vẽ biểu đồ khi có dữ liệu
if (stats.totalGames > 0) {

    requestAnimationFrame(() => {

        if (!statsScreen.hidden && !playerStats.hidden) {
            renderScoreChart(history);
            renderAnswerChart(stats);
        }

    });
}
}
// ==========================================
// QUẢN LÝ LỊCH SỬ CHƠI
// ==========================================

// Số lượt chơi trên mỗi trang
const HISTORY_PER_PAGE = 5;

// Trang hiện tại
let currentHistoryPage = 1;

// Danh sách lịch sử đang hiển thị
let displayedHistory = [];
// ==========================================
// ĐỊNH DẠNG THÔNG TIN LỊCH SỬ
// ==========================================

// Tên chế độ chơi
function getHistoryMode(mode) {
    const modes = {
        guess: "🧩 Đoán từ",
        fill: "✏️ Điền từ"
    };

    return modes[mode] || "Không xác định";
}

// Tên độ khó
function getHistoryLevel(level) {
    const levels = {
        easy: "🌱 Dễ",
        medium: "🌷 Trung bình",
        hard: "🔥 Khó"
    };

    return levels[level] || "Không xác định";
}

// Định dạng ngày giờ
function formatHistoryDate(playedAt) {
    const date = new Date(playedAt);

    if (Number.isNaN(date.getTime())) {
        return {
            date: "--/--/----",
            time: "--:--"
        };
    }

    return {
        date: date.toLocaleDateString("vi-VN", {
            day: "2-digit",
            month: "2-digit",
            year: "numeric"
        }),

        time: date.toLocaleTimeString("vi-VN", {
            hour: "2-digit",
            minute: "2-digit",
            hour12: false
        })
    };
}
// ==========================================
// TẠO MỘT DÒNG LỊCH SỬ
// ==========================================

function createHistoryRow(game, index) {

    const row = document.createElement("tr");

    // Hiệu ứng xuất hiện lần lượt
    row.style.animationDelay = `${index * 0.06}s`;

    // Hàm tạo ô dữ liệu
    function createCell(text, className = "") {
        const cell = document.createElement("td");

        cell.textContent = text;
        cell.className = className;

        row.appendChild(cell);

        return cell;
    }

    // 1. Ngày và giờ chơi
    const dateInfo = formatHistoryDate(game.playedAt);

    const dateCell = createCell("");

    const dateWrapper = document.createElement("div");
    dateWrapper.className = "history-date";

    const dateText = document.createElement("strong");
    dateText.textContent = dateInfo.date;

    const timeText = document.createElement("span");
    timeText.textContent = dateInfo.time;

    dateWrapper.append(dateText, timeText);
    dateCell.appendChild(dateWrapper);

    // 2. Chế độ chơi
    const modeCell = createCell("");

    const mode = document.createElement("span");
    mode.className = "history-mode";
    mode.textContent = getHistoryMode(game.mode);

    modeCell.appendChild(mode);

    // 3. Độ khó
    const levelCell = createCell("");

    const level = document.createElement("span");
    level.className = "history-level";

    if (["easy", "medium", "hard"].includes(game.level)) {
        level.classList.add(game.level);
    }

    level.textContent = getHistoryLevel(game.level);

    levelCell.appendChild(level);

    // 4. Số câu đúng
    createCell(game.correct, "history-correct");

    // 5. Số câu sai
    createCell(game.wrong, "history-wrong");

    // 6. Số câu hết giờ
    createCell(game.timeout, "history-timeout");

    // 7. Số gợi ý đã dùng
    createCell(
        `${game.hintsUsed}/${MAX_HINTS}`,
        "history-hints"
    );

    // 8. Thời gian trả lời
    createCell(
        formatGameTime(game.duration),
        "history-duration"
    );

    // 9. Điểm thưởng
    const pointsCell = createCell("");

    const points = document.createElement("span");
    points.className = "history-points";

    points.textContent =
        `⭐ ${game.points.toLocaleString("vi-VN")}`;

    pointsCell.appendChild(points);

    return row;
}
// ==========================================
// THUẬT TOÁN PHÂN TRANG
// ==========================================

function renderHistoryPage() {

    const tableBody = document.getElementById(
        "history-table-body"
    );

    const pageInfo = document.getElementById(
        "history-page-info"
    );

    const pageNumbers = document.getElementById(
        "history-page-numbers"
    );

    const prevButton = document.getElementById(
        "history-prev"
    );

    const nextButton = document.getElementById(
        "history-next"
    );

    // Tổng số lượt chơi
    const total = displayedHistory.length;

    // Tính tổng số trang
    const totalPages = Math.ceil(
        total / HISTORY_PER_PAGE
    );

    // Xóa dữ liệu trang trước
    tableBody.replaceChildren();
    pageNumbers.replaceChildren();

    if (total === 0) {
        pageInfo.textContent = "Hiển thị 0 lượt chơi";

        prevButton.disabled = true;
        nextButton.disabled = true;

        return;
    }

    // Giới hạn trang hợp lệ
    currentHistoryPage = Math.max(
        1,
        Math.min(currentHistoryPage, totalPages)
    );

    // Vị trí bắt đầu
    const start =
        (currentHistoryPage - 1) * HISTORY_PER_PAGE;

    // Vị trí kết thúc
    const end = Math.min(
        start + HISTORY_PER_PAGE,
        total
    );

    // Lấy dữ liệu của trang hiện tại
    const pageData = displayedHistory.slice(
        start,
        end
    );

    // Hiển thị từng dòng
    pageData.forEach((game, index) => {
        const row = createHistoryRow(game, index);

        tableBody.appendChild(row);
    });

    // Thông tin phân trang
    pageInfo.textContent =
        `Hiển thị ${start + 1}–${end} / ${total} lượt chơi`;

    // Vô hiệu hóa nút khi cần
    prevButton.disabled = currentHistoryPage === 1;

    nextButton.disabled =
        currentHistoryPage === totalPages;

    // Giới hạn hiển thị tối đa 5 nút số trang
    const firstPage = Math.max(
        1,
        Math.min(currentHistoryPage - 2, totalPages - 4)
    );

    const lastPage = Math.min(
        totalPages,
        firstPage + 4
    );

    // Tạo các nút chuyển trang
    for (let i = firstPage; i <= lastPage; i++) {

        const button = document.createElement("button");

        button.type = "button";
        button.className = "history-page-button";
        button.textContent = i;

        if (i === currentHistoryPage) {
            button.classList.add("active");

            button.setAttribute(
                "aria-current", "page"
            );
        }

        button.addEventListener("click", () => {
            currentHistoryPage = i;
            renderHistoryPage();
        });

        pageNumbers.appendChild(button);
    }
}
// ==========================================
// XỬ LÝ CHUYỂN TRANG
// ==========================================

document.getElementById("history-prev")
    .addEventListener("click", () => {

        if (currentHistoryPage > 1) {
            currentHistoryPage--;
            renderHistoryPage();
        }
    });

document.getElementById("history-next")
    .addEventListener("click", () => {

        const totalPages = Math.ceil(
            displayedHistory.length / HISTORY_PER_PAGE
        );

        if (currentHistoryPage < totalPages) {
            currentHistoryPage++;
            renderHistoryPage();
        }
    });
// ==========================================
// HIỂN THỊ DANH SÁCH LỊCH SỬ
// ==========================================

function renderGameHistory(history) {

    const historySection = document.getElementById(
        "stats-history"
    );

    const historyTotal = document.getElementById(
        "history-total"
    );

    // Lọc dữ liệu hợp lệ và sắp xếp mới nhất trước
    displayedHistory = history
        .filter(game =>
            game &&
            Number.isFinite(game.points) &&
            Number.isFinite(game.duration) &&
            Number.isFinite(game.correct) &&
            Number.isFinite(game.wrong) &&
            Number.isFinite(game.timeout) &&
            Number.isFinite(game.hintsUsed) &&
            Number.isFinite(Date.parse(game.playedAt))
        )
        .sort((a, b) =>
            new Date(b.playedAt) - new Date(a.playedAt)
        );

    // Trở về trang đầu tiên
    currentHistoryPage = 1;

    // Ẩn bảng nếu chưa có dữ liệu
    historySection.hidden = displayedHistory.length === 0;

    // Cập nhật tổng lượt chơi
    historyTotal.textContent =
        `${displayedHistory.length} lượt chơi`;

    // Vẽ bảng
    renderHistoryPage();
}
// ==========================================
// THUẬT TOÁN LỌC THEO CHẾ ĐỘ CHƠI
// ==========================================

function filterGameHistory(history, mode) {

    // Hiển thị tất cả chế độ
    if (mode === "all") {
        return history;
    }

    // Lọc các lượt chơi có chế độ tương ứng
    return history.filter(game =>
        game && game.mode === mode
    );
}

// ==========================================
// XỬ LÝ SỰ KIỆN THAY ĐỔI BỘ LỌC
// ==========================================

const statsModeFilter = document.getElementById(
    "stats-mode-filter"
);

statsModeFilter.addEventListener("change", () => {

    // Đưa bảng lịch sử về trang đầu
    currentHistoryPage = 1;

    // Cập nhật toàn bộ thống kê
    renderPlayerStats();
});

