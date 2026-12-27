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
    // Tự động tải dữ liệu hiệu năng thuật toán
if (tab === "algorithm") {

    // Chỉ gọi API khi chưa có dữ liệu
    if (!treeStatistics || !spellingStatistics) {
        loadAlgorithmStats();
    }

}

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
    // Mở đúng trò chơi theo bộ lọc đang chọn
    emptyState.querySelector(".stats-play-button").dataset.mode =
        selectedMode === "fill" ? "fill" : "guess";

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

// ==========================================
// HÀM HỖ TRỢ TẠO PHẦN TỬ SVG
// ==========================================

function createAlgoSVGElement(tag, attributes = {}) {

    const element = document.createElementNS(
        "http://www.w3.org/2000/svg",
        tag
    );

    Object.entries(attributes).forEach(
        ([key, value]) => {

            element.setAttribute(key, value);

        }
    );

    return element;
}

// ==========================================
// TÍNH GIỚI HẠN TRỤC TUNG
// ==========================================

function getAlgoAxisMax(maxValue) {

    if (!Number.isFinite(maxValue) || maxValue <= 0) {
        return 1;
    }

    const magnitude = Math.pow(
        10,
        Math.floor(Math.log10(maxValue))
    );

    const step = magnitude / 2;

    return Math.ceil(maxValue / step) * step;
}

// ==========================================
// VẼ BIỂU ĐỒ CỘT SO SÁNH THUẬT TOÁN
// ==========================================

function renderAlgoBarChart(
    containerId,
    data,
    unit,
    digits = 2,
    fixedAxisMax = null
) {

    const container = document.getElementById(
        containerId
    );

    if (!container || !data.length) return;

    // Xóa biểu đồ cũ
    container.replaceChildren();

    // Kích thước vùng vẽ
    const width = 460;
    const height = 250;

    const margin = {
        top: 32,
        right: 15,
        bottom: 40,
        left: 72
    };

    const chartWidth =
        width - margin.left - margin.right;

    const chartHeight =
        height - margin.top - margin.bottom;

    // Tìm giá trị lớn nhất
    const maxValue = Math.max(
        ...data.map(item => item.value)
    );

    const axisMax = fixedAxisMax !== null
    ? Math.max(fixedAxisMax, getAlgoAxisMax(maxValue))
    : getAlgoAxisMax(maxValue);
    // Tạo SVG
    const svg = createAlgoSVGElement("svg", {

        viewBox: `0 0 ${width} ${height}`,

        preserveAspectRatio: "xMidYMid meet",

        role: "group",

        "aria-label": "Biểu đồ so sánh thuật toán"
    });

    const defs = createAlgoSVGElement("defs");

    svg.appendChild(defs);

    // ======================================
    // VẼ ĐƯỜNG LƯỚI VÀ TRỤC TUNG
    // ======================================

    const gridCount = 5;

    for (let i = 0; i <= gridCount; i++) {

        const value = axisMax * i / gridCount;

        const y =
            margin.top +
            chartHeight -
            (value / axisMax) * chartHeight;

        // Đường lưới ngang
        const line = createAlgoSVGElement("line", {

            x1: margin.left,
            y1: y,

            x2: width - margin.right,
            y2: y,

            class: "algo-grid-line"
        });

        svg.appendChild(line);

        // Giá trị trục tung
        const label = createAlgoSVGElement("text", {

            x: margin.left - 10,
            y: y + 4,

            "text-anchor": "end",

            class: "algo-axis-text"
        });

        label.textContent = formatAlgoNumber(
            value,
            Math.max(digits, 2)
        );

        svg.appendChild(label);
    }

    // ======================================
    // KHỞI TẠO TOOLTIP
    // ======================================

    const tooltip = document.createElement("div");

    tooltip.className = "algo-tooltip";

    tooltip.hidden = true;

    // ======================================
    // VẼ TỪNG CỘT DỮ LIỆU
    // ======================================

    const slotWidth = chartWidth / data.length;

    const barWidth = Math.min(
        88,
        slotWidth * 0.55
    );

    data.forEach((item, index) => {

        // Tính tọa độ cột

        const centerX =
            margin.left +
            slotWidth * index +
            slotWidth / 2;

        const x = centerX - barWidth / 2;

        const barHeight =
            (item.value / axisMax) * chartHeight;

        const y =
            margin.top +
            chartHeight -
            barHeight;

        // ==================================
        // TẠO GRADIENT
        // ==================================

        const gradientId =
            `${containerId}-gradient-${index}`;

        const gradient = createAlgoSVGElement(
            "linearGradient",
            {
                id: gradientId,
                x1: "0%",
                y1: "0%",
                x2: "0%",
                y2: "100%"
            }
        );

        const startColor = createAlgoSVGElement(
            "stop",
            {
                offset: "0%",
                "stop-color": item.color
            }
        );

        const endColor = createAlgoSVGElement(
            "stop",
            {
                offset: "100%",
                "stop-color": item.lightColor
            }
        );

        gradient.append(startColor, endColor);

        defs.appendChild(gradient);

        // ==================================
        // VẼ CỘT
        // ==================================

        const bar = createAlgoSVGElement("rect", {

            x: x,
            y: y,

            width: barWidth,
            height: barHeight,

            rx: Math.min(9, barHeight / 2),
            ry: Math.min(9, barHeight / 2),

            fill: `url(#${gradientId})`,

            class: "algo-bar"
        });

        bar.style.animationDelay =
            `${index * 0.15}s`;

        svg.appendChild(bar);

        // ==================================
        // GIÁ TRỊ TRÊN ĐẦU CỘT
        // ==================================

        const valueText = createAlgoSVGElement(
            "text",
            {
                x: centerX,
                y: y - 10,

                "text-anchor": "middle",

                class: "algo-bar-value"
            }
        );

        valueText.textContent =
            formatAlgoNumber(item.value, digits);

        svg.appendChild(valueText);

        // ==================================
        // TÊN THUẬT TOÁN
        // ==================================

        const nameText = createAlgoSVGElement(
            "text",
            {
                x: centerX,

                y: height - 12,

                "text-anchor": "middle",

                class: "algo-bar-label"
            }
        );

        nameText.textContent = item.label;

        svg.appendChild(nameText);

        // ==================================
        // VÙNG TƯƠNG TÁC
        // ==================================

        const hitArea = createAlgoSVGElement(
            "rect",
            {
                x: x,

                y: margin.top,

                width: barWidth,

                height: chartHeight,

                fill: "transparent",

                tabindex: "0",

                role: "img",

                "aria-label":
                    `${item.label}: ${
                        formatAlgoNumber(
                            item.value,
                            digits
                        )
                    } ${unit}`
            }
        );

        hitArea.style.cursor = "pointer";

        svg.appendChild(hitArea);

        // Hiển thị tooltip
        function showTooltip() {

            tooltip.textContent =
                `${item.label}: ${
                    formatAlgoNumber(item.value, digits)
                } ${unit}`;

            tooltip.hidden = false;

            const areaRect =
                hitArea.getBoundingClientRect();

            const containerRect =
                container.getBoundingClientRect();

            const tooltipX =
                areaRect.left -
                containerRect.left +
                areaRect.width / 2 -
                tooltip.offsetWidth / 2;

            tooltip.style.left =
                `${Math.max(
                    0,
                    Math.min(
                        tooltipX,
                        container.clientWidth -
                        tooltip.offsetWidth
                    )
                )}px`;

            tooltip.style.top = "0px";

            bar.style.filter =
                "brightness(1.05) " +
                "drop-shadow(0 4px 5px " +
                "rgba(112,83,181,0.22))";
        }

        // Ẩn tooltip
        function hideTooltip() {

            tooltip.hidden = true;

            bar.style.filter = "";
        }

        hitArea.addEventListener(
            "mouseenter",
            showTooltip
        );

        hitArea.addEventListener(
            "mouseleave",
            hideTooltip
        );

        hitArea.addEventListener(
            "focus",
            showTooltip
        );

        hitArea.addEventListener(
            "blur",
            hideTooltip
        );

        hitArea.addEventListener(
            "click",
            showTooltip
        );
    });

    container.append(svg, tooltip);
}