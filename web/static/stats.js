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

    // Đọc lịch sử đã lưu
    const history = getGameHistory();

    // Tính toán thống kê
    const stats = calculatePlayerStats(history);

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