// ==========================================
// VITYPE - BIỂU ĐỒ TIẾN ĐỘ ĐIỂM SỐ
// ==========================================

function renderScoreChart(history) {

    const container =
        document.getElementById("score-chart");

    container.replaceChildren();

    // Lấy tối đa 10 lượt chơi gần nhất
    // Sắp xếp từ cũ đến mới
    const games = history
        .filter(game =>
            game &&
            Number.isFinite(game.points) &&
            game.points >= 0
        )
        .slice(0, 10)
        .reverse();

    if (games.length === 0) {
        return;
    }

    const description =
        document.getElementById(
            "chart-progress-description"
        );

    description.textContent =
        games.length === 1
            ? "Chơi thêm một lượt để so sánh."
            : `${games.length} lượt gần nhất, từ cũ đến mới`;

    // Kích thước biểu đồ
    const width = Math.max(
        container.clientWidth,
        230
    );

    const height = container.clientHeight || 250;

    // Khoảng cách với các cạnh
    const left = 45;
    const right = 25;
    const top = 25;
    const bottom = 35;

    const chartWidth = width - left - right;

    const chartHeight = height - top - bottom;

    // Điểm tối đa của một lượt chơi
    const maxScore = Math.max(
        1500,
        ...games.map(game => game.points)
    );

    // Tính tọa độ các điểm dữ liệu
    const points = games.map((game, index) => {

        const x = games.length === 1

            ? left + chartWidth / 2

            : left +
              index * chartWidth / (games.length - 1);

        const y =
            top +
            chartHeight -
            (game.points / maxScore) * chartHeight;

        return {
            x,
            y,
            game
        };
    });

    // Tạo SVG
    const svgNamespace =
        "http://www.w3.org/2000/svg";

    const svg =
        document.createElementNS(
            svgNamespace,
            "svg"
        );

    svg.setAttribute(
        "viewBox",
        `0 0 ${width} ${height}`
    );

    svg.setAttribute(
        "aria-label",
        "Biểu đồ tiến độ điểm số"
    );

    // Tạo các thành phần bên trong SVG
    let content = `

        <defs>

            <linearGradient
                id="scoreGradient"
                x1="0%"
                y1="0%"
                x2="0%"
                y2="100%">

                <stop
                    offset="0%"
                    stop-color="#B99AF5"
                    stop-opacity="0.48"
                />

                <stop
                    offset="100%"
                    stop-color="#E9DFFF"
                    stop-opacity="0.08"
                />

            </linearGradient>

        </defs>
    `;

    // Vẽ các đường lưới và trục tung
    for (let i = 0; i <= 5; i++) {

        const value =
            Math.round(maxScore * i / 5);

        const y =
            top + chartHeight -
            chartHeight * i / 5;

        content += `

            <line
                x1="${left}"
                y1="${y}"
                x2="${width - right}"
                y2="${y}"
                class="chart-grid-line"
            />

            <text
                x="${left - 10}"
                y="${y + 4}"
                text-anchor="end"
                class="chart-axis-text">

                ${value.toLocaleString("vi-VN")}

            </text>
        `;
    }

    // Vẽ đường cong nối các điểm
    if (points.length > 1) {

        let path =
            `M ${points[0].x} ${points[0].y}`;

        for (let i = 1; i < points.length; i++) {

            const previous = points[i - 1];
            const current = points[i];

            const middleX =
                (previous.x + current.x) / 2;

            path += `

                C ${middleX} ${previous.y},
                  ${middleX} ${current.y},
                  ${current.x} ${current.y}
            `;
        }

        const lastPoint =
            points[points.length - 1];

        const areaPath = `

            ${path}

            L ${lastPoint.x} ${top + chartHeight}

            L ${points[0].x} ${top + chartHeight}

            Z
        `;

        // Tô màu gradient và vẽ đường điểm số
        content += `

            <path
                d="${areaPath}"
                fill="url(#scoreGradient)"
            />

            <path
                d="${path}"
                pathLength="1"
                class="chart-score-line"
            />
        `;
    }

    // Vẽ các điểm dữ liệu và nhãn trục hoành
    points.forEach((point, index) => {

        const label =
            games.length > 5 || width < 350
                ? index + 1
                : "Lượt " + (index + 1);

        content += `

            <circle
                cx="${point.x}"
                cy="${point.y}"
                r="5"
                class="chart-point"
                tabindex="0"
                data-index="${index}"
                aria-label="Lượt ${index + 1}, ${point.game.points} điểm"
            />

            <text
                x="${point.x}"
                y="${height - 9}"
                text-anchor="middle"
                class="chart-axis-text">

                ${label}

            </text>
        `;
    });

    svg.innerHTML = content;

    container.appendChild(svg);

    // Tạo bảng thông tin chi tiết
    const tooltip = document.createElement("div");

    tooltip.className = "chart-tooltip";
    tooltip.hidden = true;

    container.appendChild(tooltip);

    // Xử lý khi di chuột vào từng điểm
    svg.querySelectorAll(".chart-point")
        .forEach((dot, index) => {

            const point = points[index];

            const game = point.game;

            function showTooltip() {

                const modeName =
                    game.mode === "guess"
                        ? "Đoán ngôn từ"
                        : "Điền từ";

                const levelNames = {
                    easy: "Dễ",
                    medium: "Trung bình",
                    hard: "Khó"
                };

                const levelName =
                    levelNames[game.level] || "Chưa rõ";

                const date =
                    new Date(game.playedAt);

                const dateText =
                    Number.isNaN(date.getTime())
                        ? "Chưa có thời gian"
                        : date.toLocaleString("vi-VN");

                tooltip.textContent =
                    `🎮 ${modeName}\n` +
                    `🌱 ${levelName}\n` +
                    `⭐ ${game.points.toLocaleString("vi-VN")} điểm\n` +
                    `🎯 Chính xác ${game.accuracy}%\n` +
                    `📅 ${dateText}`;

                tooltip.hidden = false;

                // Giữ bảng thông tin trong khung
                const tooltipWidth =
                    tooltip.offsetWidth;

                const tooltipHeight =
                    tooltip.offsetHeight;

                const x = Math.max(
                    0,
                    Math.min(
                        point.x - tooltipWidth / 2,
                        container.clientWidth - tooltipWidth
                    )
                );

                const y =
                    point.y > tooltipHeight + 12

                        ? point.y - tooltipHeight - 12

                        : point.y + 12;

                tooltip.style.left = x + "px";
                tooltip.style.top = y + "px";
            }

            function hideTooltip() {
                tooltip.hidden = true;
            }

            dot.addEventListener(
                "mouseenter",
                showTooltip
            );

            dot.addEventListener(
                "mouseleave",
                hideTooltip
            );

            dot.addEventListener(
                "focus",
                showTooltip
            );

            dot.addEventListener(
                "blur",
                hideTooltip
            );

            dot.addEventListener(
                "click",
                showTooltip
            );
        });
}
// ==========================================
// BIỂU ĐỒ TRÒN KẾT QUẢ TRẢ LỜI
// ==========================================

function renderAnswerChart(stats) {
    const chart = document.getElementById("answer-chart");
    const legend = document.getElementById("answer-legend");

    if (!chart || !legend) return;

    // Xóa biểu đồ cũ trước khi vẽ lại
    chart.replaceChildren();
    legend.replaceChildren();

    const total = stats.totalQuestions;

    if (!total) return;

    // Dữ liệu biểu đồ
    const data = [
        {
            label: "Đúng",
            value: stats.totalCorrect,
            color: "#9DCCFA",
            textColor: "#334E9E"
        },
        {
            label: "Sai",
            value: stats.totalWrong,
            color: "#F4A8C9",
            textColor: "#B83E76"
        },
        {
            label: "Hết giờ",
            value: stats.totalTimeout,
            color: "#BDA7EF",
            textColor: "#7053B5"
        }
    ];

    const svgNS = "http://www.w3.org/2000/svg";

    const svg = document.createElementNS(svgNS, "svg");

    svg.setAttribute("viewBox", "0 0 220 220");
    svg.setAttribute("aria-label", "Kết quả trả lời");

    // Vẽ vòng tròn nền
    const background = document.createElementNS(
        svgNS, "circle"
    );

    background.setAttribute("cx", "110");
    background.setAttribute("cy", "110");
    background.setAttribute("r", "84");
    background.setAttribute("class", "donut-background");

    svg.appendChild(background);
    chart.appendChild(svg);

    // Nội dung ở giữa biểu đồ
    const center = document.createElement("div");
    center.className = "donut-center";

    const centerValue = document.createElement("strong");
    centerValue.className = "donut-value";

    const centerLabel = document.createElement("span");
    centerLabel.className = "donut-label";

    center.append(centerValue, centerLabel);
    chart.appendChild(center);

    const segments = [];
    const legendItems = [];

    // Hiển thị độ chính xác mặc định
    function resetCenter() {
        centerValue.textContent = stats.accuracy + "%";
        centerValue.style.color = "#7053B5";

        centerLabel.textContent = "Độ chính xác";

        segments.forEach(segment => {
            segment.classList.remove(
                "is-active", "is-muted"
            );
        });

        legendItems.forEach(item => {
            item.classList.remove("is-active");
        });
    }

    // Hiển thị thông tin khi tương tác
    function highlightSegment(index) {
        const item = data[index];

        const percentage = Math.round(
            item.value / total * 100
        );

        centerValue.textContent = percentage + "%";
        centerValue.style.color = item.textColor;

        centerLabel.textContent =
            `${item.label}: ${item.value} câu`;

        segments.forEach((segment, i) => {
            segment.classList.toggle(
                "is-active", i === index
            );

            segment.classList.toggle(
                "is-muted", i !== index
            );
        });

        legendItems.forEach((element, i) => {
            element.classList.toggle(
                "is-active", i === index
            );
        });
    }

    // Vị trí bắt đầu của từng phần
    let offset = 0;

    data.forEach((item, index) => {

        // Tính tỉ lệ phần trăm
        const percentage = item.value / total * 100;

        const segment = document.createElementNS(
            svgNS, "circle"
        );

        segment.setAttribute("cx", "110");
        segment.setAttribute("cy", "110");
        segment.setAttribute("r", "84");

        segment.setAttribute("pathLength", "100");
        segment.setAttribute("stroke", item.color);

        segment.setAttribute(
            "class", "donut-segment"
        );

        const dashArray =
            `${percentage} ${100 - percentage}`;

        segment.setAttribute(
            "stroke-dasharray", dashArray
        );

        segment.style.setProperty(
            "--segment-length", dashArray
        );

        // Xoay từng phần theo tỉ lệ tích lũy
        const rotation = offset * 3.6 - 90;

        segment.setAttribute(
            "transform",
            `rotate(${rotation} 110 110)`
        );

        segments.push(segment);

        // Chỉ vẽ phần có dữ liệu
        if (item.value > 0) {
            segment.setAttribute("tabindex", "0");

            segment.setAttribute(
                "aria-label",
                `${item.label}: ${item.value} câu`
            );

            svg.appendChild(segment);
        }

        offset += percentage;

        // Tạo chú thích
        const button = document.createElement("button");

        button.type = "button";
        button.className = "answer-legend-item";

        const dot = document.createElement("span");

        dot.className = "answer-legend-dot";
        dot.style.backgroundColor = item.color;

        const label = document.createElement("span");
        label.textContent = item.label;

        const count = document.createElement("strong");

        count.className = "answer-legend-count";
        count.textContent = item.value;

        button.append(dot, label, count);

        legend.appendChild(button);
        legendItems.push(button);

        // Xử lý tương tác chuột và bàn phím
        [segment, button].forEach(element => {

            element.addEventListener("mouseenter", () => {
                highlightSegment(index);
            });

            element.addEventListener(
                "mouseleave", resetCenter
            );

            element.addEventListener("focus", () => {
                highlightSegment(index);
            });

            element.addEventListener(
                "blur", resetCenter
            );

            element.addEventListener("click", () => {
                highlightSegment(index);
            });
        });
    });

    resetCenter();
}