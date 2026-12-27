// ==========================================
// THỐNG KÊ HIỆU NĂNG THUẬT TOÁN
// ==========================================

// Lưu kết quả thực nghiệm
let treeStatistics = null;
let spellingStatistics = null;

// Trạng thái tải dữ liệu
let algorithmStatsLoading = false;


// ==========================================
// ĐỊNH DẠNG SỐ LIỆU
// ==========================================

function formatAlgoNumber(value, digits = 2) {

    if (!Number.isFinite(value)) {
        return "—";
    }

    return value.toLocaleString("vi-VN", {
        maximumFractionDigits: digits
    });
}


// ==========================================
// HIỂN THỊ TRẠNG THÁI
// ==========================================

function showAlgorithmStatus(message, isError = false) {

    const status = document.getElementById(
        "algo-status"
    );

    status.textContent = message;

    status.classList.toggle("error", isError);

    status.hidden = !message;
}


// ==========================================
// GỌI API THỐNG KÊ
// ==========================================

async function fetchAlgorithmData(url) {

    const response = await fetch(url);

    if (!response.ok) {
        throw new Error(
            `Không thể tải ${url} (HTTP ${response.status})`
        );
    }

    return response.json();
}


// ==========================================
// HIỂN THỊ 4 THẺ TỔNG QUAN
// ==========================================

function renderAlgorithmOverview(summary) {

    // Quy mô từ điển

    document.getElementById(
        "algo-dictionary-size"
    ).textContent = formatAlgoNumber(
        summary.dictionary_size
    );

    // Tổng mẫu kiểm thử

    document.getElementById(
        "algo-total-samples"
    ).textContent = formatAlgoNumber(
        summary.total_samples
    );

    // Tổng số loại lỗi

    document.getElementById(
        "algo-error-types"
    ).textContent =
        `${summary.error_types} loại lỗi chính tả`;

    // Độ chính xác Top-1

    document.getElementById(
        "algo-top1"
    ).textContent =
        `${formatAlgoNumber(summary.top1_pct)}%`;

    // Độ chính xác Top-3

    document.getElementById(
        "algo-top3"
    ).textContent =
        `${formatAlgoNumber(summary.top3_pct)}%`;
}


// ==========================================
// CẬP NHẬT MÔ TẢ BIỂU ĐỒ
// ==========================================

function renderAlgorithmDescriptions() {

    const tree = treeStatistics;
    const spelling = spellingStatistics;

    // Mô tả Trie và Radix Tree

    document.getElementById(
       "algo-tree-description"
    ).textContent =
       `${formatAlgoNumber(tree.total_entries)} mục từ` +
       ` · Trung vị ${tree.repetitions} lần đo`;

    // Mô tả BK-Tree

    const benchmark = spelling.benchmark[0];

    document.getElementById(
        "algo-benchmark-description"
    ).textContent =
        `Thời gian trung bình trên ${
            formatAlgoNumber(benchmark.queries)
        } truy vấn`;

    // Mô tả độ chính xác

    const summary = spelling.summary;

    document.getElementById(
        "algo-accuracy-description"
    ).textContent =
        `Levenshtein + Telex/VNI · ${
            formatAlgoNumber(summary.total_samples)
        } mẫu kiểm thử`;

    // Tính chênh lệch Top-3 và Top-1

    const improvement =
        summary.top3_pct - summary.top1_pct;

    document.getElementById(
        "algo-accuracy-improvement"
    ).textContent =
        `Top-3 cao hơn Top-1 ${
            formatAlgoNumber(improvement)
        } điểm phần trăm`;
}


// ==========================================
// TẢI TOÀN BỘ DỮ LIỆU THỰC NGHIỆM
// ==========================================

async function loadAlgorithmStats() {

    // Ngăn gọi API trùng lặp
    if (algorithmStatsLoading) {
        return;
    }

    algorithmStatsLoading = true;

    showAlgorithmStatus(
        "⏳ Đang đo hiệu năng thuật toán và tải kết quả thực nghiệm..."
    );

    try {

        // Gọi đồng thời hai API

        const [treeData, spellingData] =
            await Promise.all([

                fetchAlgorithmData(
                    "/api/stats/trees"
                ),

                fetchAlgorithmData(
                    "/api/stats/spelling"
                )

            ]);

        // Lưu dữ liệu

        treeStatistics = treeData;

        spellingStatistics = spellingData;

        // Hiển thị tổng quan

        renderAlgorithmOverview(
            spellingStatistics.summary
        );

        // Cập nhật mô tả

        renderAlgorithmDescriptions();

        // Vẽ biểu đồ Trie và Radix Tree
        renderTreeChart(currentTreeMetric);

        // Vẽ biểu đồ BK-Tree và vét cạn
        renderBenchmarkChart(currentDistance);

        // Vẽ biểu đồ độ chính xác theo loại lỗi
        renderAccuracyChart(accuracySortSelect.value);

        // Ẩn thông báo tải

        showAlgorithmStatus("");

    } catch (error) {

        console.error(
            "Lỗi tải thống kê thuật toán:",
            error
        );

        showAlgorithmStatus(
            "Không thể tải dữ liệu thực nghiệm. "
            + "Vui lòng kiểm tra máy chủ và thử lại.",
            true
        );

    } finally {

        algorithmStatsLoading = false;
    }
}
// ==========================================
// BIỂU ĐỒ TRIE VÀ RADIX TREE
// ==========================================

// Chỉ số mặc định là số nút
let currentTreeMetric = "nodes";

function renderTreeChart(metric = "nodes") {

    if (!treeStatistics) return;

    const data = treeStatistics;

    const unitBadge = document.getElementById(
        "algo-tree-unit"
    );

    const insight = document.getElementById(
        "algo-tree-insight"
    );

    let chartData = [];

    // ======================================
    // SO SÁNH SỐ NÚT
    // ======================================

    if (metric === "nodes") {

        chartData = [
            {
                label: "Trie",
                value: data.trie_nodes,
                color: "#79B7F2",
                lightColor: "#DCEEFF"
            },
            {
                label: "Radix Tree",
                value: data.radix_nodes,
                color: "#A18AE3",
                lightColor: "#E9DFFF"
            }
        ];

        unitBadge.textContent = "nút";

        renderAlgoBarChart(
            "algo-tree-chart",
            chartData,
            "nút",
            0
        );

        // Tính số nút chênh lệch

        const difference =
            data.trie_nodes - data.radix_nodes;

        const reduction =
            data.node_reduction_pct;

        // Nhận xét tự động

        if (difference > 0) {

            insight.innerHTML = `
                💡 Radix Tree sử dụng ít hơn
                <strong>
                    ${formatAlgoNumber(reduction)}%
                </strong>
                số nút so với Trie, tương ứng giảm
                <strong>
                    ${formatAlgoNumber(difference)}
                </strong>
                nút.
            `;

        } else if (difference < 0) {

            insight.innerHTML = `
                💡 Radix Tree sử dụng nhiều hơn
                <strong>
                    ${formatAlgoNumber(
                        Math.abs(difference)
                    )}
                </strong>
                nút so với Trie.
            `;

        } else {

            insight.textContent =
                "💡 Hai cấu trúc cây có số nút bằng nhau.";
        }

    }

    // ======================================
    // SO SÁNH THỜI GIAN TRUY VẤN
    // ======================================

    else if (metric === "time") {

        chartData = [
            {
                label: "Trie",
                value: data.trie_query_ms,
                color: "#79B7F2",
                lightColor: "#DCEEFF"
            },
            {
                label: "Radix Tree",
                value: data.radix_query_ms,
                color: "#A18AE3",
                lightColor: "#E9DFFF"
            }
        ];

        unitBadge.textContent = "ms / 8 tiền tố";

        renderAlgoBarChart(
            "algo-tree-chart",
            chartData,
            "ms",
            4
        );

        const trieTime = data.trie_query_ms;

        const radixTime = data.radix_query_ms;

        // Tính chênh lệch thời gian

        const difference = Math.abs(
            trieTime - radixTime
        );

        // Nhận xét dựa trên dữ liệu thực tế

        if (trieTime < radixTime) {

            insight.innerHTML = `
                ⚡ Trong lần đo này,
                <strong>Trie</strong>
                truy vấn nhanh hơn Radix Tree
                <strong>
                    ${formatAlgoNumber(difference, 4)} ms
                </strong>
                trên cùng 8 tiền tố.
            `;

        } else if (radixTime < trieTime) {

            insight.innerHTML = `
                ⚡ Trong lần đo này,
                <strong>Radix Tree</strong>
                truy vấn nhanh hơn Trie
                <strong>
                    ${formatAlgoNumber(difference, 4)} ms
                </strong>
                trên cùng 8 tiền tố.
            `;

        } else {

            insight.textContent =
                "⚡ Hai thuật toán có thời gian " +
                "truy vấn bằng nhau trong lần đo này.";
        }
    }
}
// ==========================================
// CHUYỂN ĐỔI CHỈ SỐ TRIE VÀ RADIX TREE
// ==========================================

const treeMetricButtons = document.querySelectorAll(
    "#algo-tree-switch [data-tree-metric]"
);

treeMetricButtons.forEach(button => {

    button.addEventListener("click", () => {

        const metric = button.dataset.treeMetric;

        // Không vẽ lại nếu đang chọn cùng chỉ số
        if (metric === currentTreeMetric) {
            return;
        }

        currentTreeMetric = metric;

        // Cập nhật trạng thái các nút

        treeMetricButtons.forEach(item => {

            const isActive =
                item.dataset.treeMetric === metric;

            item.classList.toggle(
                "active",
                isActive
            );

            item.setAttribute(
                "aria-pressed",
                String(isActive)
            );
        });

        // Vẽ lại biểu đồ
        renderTreeChart(currentTreeMetric);

    });
});
// ==========================================
// BIỂU ĐỒ BK-TREE VÀ TÌM KIẾM VÉT CẠN
// ==========================================

// Ngưỡng khoảng cách mặc định
let currentDistance = 1;

function renderBenchmarkChart(distance = 1) {

    if (!spellingStatistics) return;

    const benchmark = spellingStatistics.benchmark;

    // Tìm dữ liệu theo ngưỡng khoảng cách

    const selected = benchmark.find(
        item => item.tol === distance
    );

    const insight = document.getElementById(
        "algo-benchmark-insight"
    );

    if (!selected) {

        document.getElementById(
            "algo-benchmark-chart"
        ).replaceChildren();

        insight.textContent =
            "Chưa có dữ liệu cho ngưỡng này.";

        return;
    }

    // ======================================
    // CHUẨN BỊ DỮ LIỆU BIỂU ĐỒ
    // ======================================

    const chartData = [

        {
            label: "BK-Tree",

            value: selected.bktree_ms,

            color: "#A18AE3",

            lightColor: "#E9DFFF"
        },

        {
            label: "Vét cạn",

            value: selected.bruteforce_ms,

            color: "#EB91BB",

            lightColor: "#FCE1EE"
        }

    ];

    // ======================================
    // TÍNH THANG ĐO CHUNG CHO CÁC NGƯỠNG
    // ======================================

    const maxTime = Math.max(
        ...benchmark.flatMap(item => [
            item.bktree_ms,
            item.bruteforce_ms
        ])
    );

    const commonAxisMax = getAlgoAxisMax(maxTime);

    // ======================================
    // VẼ BIỂU ĐỒ
    // ======================================

    renderAlgoBarChart(
        "algo-benchmark-chart",
        chartData,
        "ms",
        4,
        commonAxisMax
    );

    // ======================================
    // CẬP NHẬT MÔ TẢ
    // ======================================

    document.getElementById(
        "algo-benchmark-description"
    ).textContent =
        `Thời gian trung bình trên ${
            formatAlgoNumber(selected.queries)
        } truy vấn`;

    // ======================================
    // PHÂN TÍCH KẾT QUẢ
    // ======================================

    const speedup = selected.speedup;

    const visitedPercent = selected.visited_pct;

    // Tỉ lệ nút không cần duyệt
    const skippedPercent = 100 - visitedPercent;

    // ======================================
    // NHẬN XÉT TỰ ĐỘNG
    // ======================================

    if (speedup > 1) {

        insight.innerHTML = `
            ⚡ BK-Tree nhanh gấp
            <strong>
                ${formatAlgoNumber(speedup)} lần
            </strong>
            so với vét cạn và duyệt trung bình
            <strong>
                ${formatAlgoNumber(visitedPercent)}%
            </strong>
            số nút.
        `;

    } else if (speedup > 0 && speedup < 1) {

        insight.innerHTML = `
            💡 Với ngưỡng này, vét cạn có
            thời gian truy vấn thấp hơn BK-Tree.
            BK-Tree bỏ qua trung bình
            <strong>
                ${formatAlgoNumber(skippedPercent)}%
            </strong>
            số nút.
        `;

    } else if (speedup === 1) {

        insight.textContent =
            "💡 Hai phương pháp có thời gian " +
            "truy vấn xấp xỉ bằng nhau.";

    } else {

        insight.textContent =
            "Chưa xác định được hệ số tăng tốc.";
    }
}
// ==========================================
// CHUYỂN ĐỔI NGƯỠNG KHOẢNG CÁCH
// ==========================================

const distanceButtons = document.querySelectorAll(
    "#algo-distance-switch [data-distance]"
);

distanceButtons.forEach(button => {

    button.addEventListener("click", () => {

        // Lấy ngưỡng từ nút được chọn

        const distance = Number(
            button.dataset.distance
        );

        // Không vẽ lại nếu ngưỡng không thay đổi

        if (distance === currentDistance) {
            return;
        }

        currentDistance = distance;

        // Cập nhật trạng thái các nút

        distanceButtons.forEach(item => {

            const isActive =
                Number(item.dataset.distance)
                === distance;

            item.classList.toggle(
                "active",
                isActive
            );

            item.setAttribute(
                "aria-pressed",
                String(isActive)
            );
        });

        // Vẽ lại biểu đồ theo ngưỡng mới

        renderBenchmarkChart(currentDistance);

    });
});

// ==========================================
// TÊN CÁC LOẠI LỖI CHÍNH TẢ
// ==========================================

const algorithmErrorLabels = {

    delete: "Thiếu ký tự",

    insert: "Thừa ký tự",

    substitute_key: "Gõ nhầm phím kề",

    transpose: "Đảo hai ký tự",

    missing_diacritic: "Thiếu dấu mũ/móc",

    missing_tone: "Thiếu dấu thanh",

    wrong_tone: "Sai dấu thanh",

    initial_confusion: "Nhầm phụ âm đầu",

    final_confusion: "Nhầm âm cuối",

    spelling_rule: "Sai quy tắc chính tả",

    telex_raw: "Gõ Telex chưa chuyển"
};


// Lấy tên loại lỗi bằng tiếng Việt

function getAlgorithmErrorLabel(errorType) {

    return algorithmErrorLabels[errorType]
        || errorType;
}

// ==========================================
// SẮP XẾP DỮ LIỆU ĐỘ CHÍNH XÁC
// ==========================================

function sortAccuracyData(data, sortType) {

    // Sao chép mảng để giữ nguyên dữ liệu gốc
    const sortedData = [...data];

    switch (sortType) {

        // Top-1 giảm dần

        case "top1":

            sortedData.sort(
                (a, b) => b.top1_pct - a.top1_pct
            );

            break;

        // Top-3 giảm dần

        case "top3":

            sortedData.sort(
                (a, b) => b.top3_pct - a.top3_pct
            );

            break;

        // Mức tăng lớn nhất

        case "improvement":

            sortedData.sort((a, b) => {

                const improvementA =
                    a.top3_pct - a.top1_pct;

                const improvementB =
                    b.top3_pct - b.top1_pct;

                return improvementB - improvementA;
            });

            break;

        // Thứ tự ban đầu

        default:

            break;
    }

    return sortedData;
}

// ==========================================
// TẠO THANH NGANG BIỂU DIỄN PHẦN TRĂM
// ==========================================

function createAccuracyTrack(value, className, delay) {

    // Thanh nền
    const track = document.createElement("div");

    track.className = "algo-track";

    // Thanh giá trị
    const fill = document.createElement("div");

    fill.className =
        `algo-track-fill ${className}`;

    // Giới hạn giá trị từ 0 đến 100
    const percentage = Math.max(
        0,
        Math.min(value, 100)
    );

    fill.style.width = `${percentage}%`;

    // Hiệu ứng xuất hiện lần lượt
    fill.style.animationDelay = `${delay}s`;

    track.appendChild(fill);

    return track;
}

// ==========================================
// BIỂU ĐỒ ĐỘ CHÍNH XÁC THEO LOẠI LỖI
// ==========================================

function renderAccuracyChart(sortType = "default") {

    if (!spellingStatistics) return;

    const container = document.getElementById(
        "algo-accuracy-chart"
    );

    if (!container) return;

    // Xóa biểu đồ cũ
    container.replaceChildren();

    // Sắp xếp dữ liệu
    const data = sortAccuracyData(
        spellingStatistics.accuracy,
        sortType
    );

    // ======================================
    // TẠO TRỤC PHẦN TRĂM
    // ======================================

    const axis = document.createElement("div");

    axis.className =
        "algo-accuracy-row algo-accuracy-axis";

    axis.innerHTML = `
        <span>Loại lỗi</span>

        <div class="algo-scale">
            <span>0%</span>
            <span>25%</span>
            <span>50%</span>
            <span>75%</span>
            <span>100%</span>
        </div>

        <span class="algo-top1-value">
            Top-1
        </span>

        <span class="algo-top3-value">
            Top-3
        </span>
    `;

    container.appendChild(axis);

    // ======================================
    // TẠO TOOLTIP
    // ======================================

    const tooltip = document.createElement("div");

    tooltip.className = "algo-tooltip";

    tooltip.hidden = true;

    container.appendChild(tooltip);

    // ======================================
    // DUYỆT DANH SÁCH CÁC LOẠI LỖI
    // ======================================

    data.forEach((item, index) => {

        const row = document.createElement("div");

        row.className = "algo-accuracy-row";

        row.tabIndex = 0;

        // Tên loại lỗi

        const label = document.createElement("span");

        label.className = "algo-error-label";

        label.textContent = getAlgorithmErrorLabel(
            item.error_type
        );

        // Khung chứa hai thanh ngang

        const tracks = document.createElement("div");

        tracks.className = "algo-track-group";

        // Thanh Top-1

        const top1Track = createAccuracyTrack(
            item.top1_pct,
            "algo-track-top1",
            index * 0.05
        );

        // Thanh Top-3

        const top3Track = createAccuracyTrack(
            item.top3_pct,
            "algo-track-top3",
            index * 0.05 + 0.08
        );

        tracks.append(
            top1Track,
            top3Track
        );

        // Giá trị Top-1

        const top1Value = document.createElement(
            "span"
        );

        top1Value.className = "algo-top1-value";

        top1Value.textContent =
            `${formatAlgoNumber(item.top1_pct)}%`;

        // Giá trị Top-3

        const top3Value = document.createElement(
            "span"
        );

        top3Value.className = "algo-top3-value";

        top3Value.textContent =
            `${formatAlgoNumber(item.top3_pct)}%`;

        // Thêm các thành phần vào dòng

        row.append(
            label,
            tracks,
            top1Value,
            top3Value
        );

        // ==================================
        // THÔNG TIN CHI TIẾT
        // ==================================

        const improvement =
            item.top3_pct - item.top1_pct;

        row.setAttribute(
            "aria-label",
            `${label.textContent}, ` +
            `Top-1 ${top1Value.textContent}, ` +
            `Top-3 ${top3Value.textContent}, ` +
            `${item.n} mẫu`
        );

        function showTooltip() {

            tooltip.replaceChildren();

            const title = document.createElement(
                "strong"
            );

            title.textContent = label.textContent;

            const samples = document.createElement(
                "div"
            );

            samples.textContent =
                `Số mẫu: ${formatAlgoNumber(item.n)}`;

            const increase = document.createElement(
                "div"
            );

            increase.textContent =
                `Mức tăng: ${
                    formatAlgoNumber(improvement)
                } điểm phần trăm`;

            const time = document.createElement(
                "div"
            );

            time.textContent =
                `Trung bình: ${
                    formatAlgoNumber(item.avg_ms, 4)
                } ms/mẫu`;

            tooltip.append(
                title,
                samples,
                increase,
                time
            );

            tooltip.hidden = false;

            // Đặt tooltip phía trên dòng dữ liệu

            tooltip.style.left = "50%";

            tooltip.style.transform =
                "translateX(-50%)";

            tooltip.style.top =
                `${row.offsetTop -
                    tooltip.offsetHeight - 8}px`;
        }

        function hideTooltip() {

            tooltip.hidden = true;
        }

        // Xử lý chuột

        row.addEventListener(
            "mouseenter",
            showTooltip
        );

        row.addEventListener(
            "mouseleave",
            hideTooltip
        );

        // Hỗ trợ bàn phím

        row.addEventListener(
            "focus",
            showTooltip
        );

        row.addEventListener(
            "blur",
            hideTooltip
        );

        container.appendChild(row);
    });
}

// ==========================================
// XỬ LÝ SỰ KIỆN SẮP XẾP ĐỘ CHÍNH XÁC
// ==========================================

const accuracySortSelect = document.getElementById(
    "algo-accuracy-sort"
);

accuracySortSelect.addEventListener("change", () => {

    // Lấy kiểu sắp xếp được lựa chọn
    const sortType = accuracySortSelect.value;

    // Vẽ lại biểu đồ theo thứ tự mới
    renderAccuracyChart(sortType);

});

