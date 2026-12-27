const modes = {
    guess: {
        title: "Đoán ngôn từ",
        description: "Khám phá thành ngữ và tục ngữ tiếng Việt.",
        game: true
    },

    fill: {
        title: "Điền từ còn thiếu",
        description: "Rèn luyện vốn từ qua những thử thách.",
        game: true
    },

    editor: {
        title: "Soạn thảo tự do",
        description: "Gợi ý từ và kiểm tra chính tả.",
        game: false,
        info: "Trình soạn thảo đang được phát triển."
    },

    stats: {
        title: "Thống kê",
        description: "Theo dõi kết quả và hiệu năng thuật toán.",
        game: false,
        info: "Số liệu sẽ được hiển thị sau khi nhóm thực nghiệm."
    }
};

const homeScreen = document.getElementById("home-screen");
const modeScreen = document.getElementById("mode-screen");
const levelSelector = document.getElementById("level-selector");
const levelStatus = document.getElementById("level-status");
const modeInfo = document.getElementById("mode-info");
const editorScreen = document.getElementById("editor-screen");

let currentMode = "home";
let selectedLevel = null;

// Dữ liệu ba mức độ
const levels = [
    {
        key: "easy",
        name: "Dễ",
        desc: "Làm quen với những thành ngữ, tục ngữ phổ biến.",
        accent: "#334E9E",
        soft: "#DCEEFF",
        cat: "#BBDFFF",
        track: "#DDE4F1"
    },
    {
        key: "medium",
        name: "Trung bình",
        desc: "Thử thách vốn từ với những câu hỏi đa dạng hơn.",
        accent: "#7053B5",
        soft: "#E9DFFF",
        cat: "#D8C9FF",
        track: "#DCD8EB"
    },
    {
        key: "hard",
        name: "Khó",
        desc: "Chinh phục những thành ngữ, tục ngữ ít gặp hơn.",
        accent: "#C44F85",
        soft: "#FCE1EE",
        cat: "#F7BBD6",
        track: "#F0DCE8"
    }
];

const catControl =
    document.getElementById("vitype-expressive-cat");

const range =
    catControl.querySelector(".range");

const sliderWrap =
    catControl.querySelector(".slider-wrap");

const difficultyTitle =
    catControl.querySelector("#vcs-level");

const difficultyDescription =
    catControl.querySelector("#vcs-desc");

const confirmButton =
    catControl.querySelector(".confirm");

let previousValue = Number(range.value);
let earTimer;

// Phân chia các giá trị nguyên thành ba tập rời nhau.
// Độ phức tạp thời gian: O(1).
function getLevelIndex(value) {
    if (value < 34) {
        return 0;
    }

    if (value < 67) {
        return 1;
    }

    return 2;
}

// Cập nhật giao diện chọn độ khó
function updateDifficulty(animate = true) {
    const value = Number(range.value);
    const index = getLevelIndex(value);
    const level = levels[index];

    sliderWrap.style.setProperty(
        "--value",
        value + "%"
    );

    // Hiệu ứng vẫy tai khi di chuyển
    if (animate && value !== previousValue) {

        sliderWrap.style.setProperty(
            "--tilt",
            value > previousValue ? "8deg" : "-8deg"
        );

        sliderWrap.classList.add("moving");

        clearTimeout(earTimer);

        earTimer = setTimeout(() => {
            sliderWrap.classList.remove("moving");
        }, 350);
    }

    previousValue = value;

    // Thay đổi biểu cảm
    catControl.dataset.level = String(index);

    // Thay đổi màu sắc
    for (const key of ["accent", "soft", "cat", "track"]) {
        catControl.style.setProperty(
            "--" + key,
            level[key]
        );
    }

    // Thay đổi tên độ khó và mô tả
    if (difficultyTitle.textContent !== level.name) {
        difficultyTitle.textContent = level.name;
        difficultyDescription.textContent = level.desc;
    }

    range.setAttribute(
        "aria-valuetext",
        level.name
    );
}

// Đặt lại lựa chọn khi chuyển màn hình
function resetDifficulty() {
    selectedLevel = null;
    levelStatus.textContent = "";

    clearTimeout(earTimer);

    sliderWrap.classList.remove("moving", "dragging");

    range.value = "50";
    previousValue = 50;

    sliderWrap.style.removeProperty("--tilt");

    updateDifficulty(false);
}
// Cập nhật hướng dẫn theo chế độ chơi
function updateGuide(mode) {

    const symbol =
        document.getElementById("guide-symbol");

    const description =
        document.getElementById("guide-description");

    const question =
        document.getElementById("guide-question");

    const blank =
        document.getElementById("guide-blank");

    const answer =
        document.getElementById("guide-answer");

    if (mode === "guess") {

        symbol.textContent = "🧩";

        description.textContent =
            "Đọc gợi ý và đoán thành ngữ, tục ngữ phù hợp với ý nghĩa.";

        question.textContent =
            "Biết ơn người đã giúp mình.";

        blank.hidden = true;

        answer.textContent =
            "Đáp án: Uống nước nhớ nguồn";

    } else if (mode === "fill") {

        symbol.textContent = "✏️";

        description.textContent =
            "Điền từ phù hợp vào chỗ còn thiếu để hoàn thành thành ngữ, tục ngữ.";

        question.textContent =
            "Uống nước nhớ ";

        blank.hidden = false;

        answer.textContent =
            "Đáp án: nguồn";
    }
}
// Chuyển màn hình
function showScreen(mode) {
    // Dừng đồng hồ khi chuyển màn hình
    stopGameTimer();
    currentMode = mode;

    gameScreen.hidden = true;
    editorScreen.hidden = mode !== "editor";
    // Điều khiển màn hình thống kê
statsScreen.hidden = mode !== "stats";

if (mode === "stats") {
    openStatsScreen();
}

    resetDifficulty();

    document.querySelectorAll(".menu button").forEach(button => {

        const isActive = button.dataset.mode === mode;

        button.classList.toggle("active", isActive);

        if (isActive) {
            button.setAttribute("aria-current", "page");
        } else {
            button.removeAttribute("aria-current");
        }
    });

    if (mode === "home") {

        homeScreen.hidden = false;
        modeScreen.hidden = true;

    } else {

        const selectedMode = modes[mode];

        homeScreen.hidden = true;
        modeScreen.hidden = false;

        document.getElementById("mode-title").textContent =
            selectedMode.title;

        document.getElementById("mode-description").textContent =
            selectedMode.description;

        levelSelector.hidden = !selectedMode.game;
        modeInfo.hidden =
    selectedMode.game ||
    mode === "editor" ||
    mode === "stats";

        modeInfo.textContent = selectedMode.info || "";
        if (selectedMode.game) {
    updateGuide(mode);
}
    }

    window.scrollTo({
        top: 0,
        behavior: "smooth"
    });
}

// Xử lý các nút điều hướng
document.querySelectorAll("[data-mode]").forEach(button => {
    button.addEventListener("click", () => {
        showScreen(button.dataset.mode);
    });
});

// Xử lý khi người chơi kéo bé mèo
range.addEventListener("input", () => {
    selectedLevel = null;
    levelStatus.textContent = "";

    updateDifficulty();
});

range.addEventListener("pointerdown", () => {
    sliderWrap.classList.add("dragging");
});

for (const eventName of [
    "pointerup",
    "pointercancel",
    "lostpointercapture",
    "blur",
    "change"
]) {
    range.addEventListener(eventName, () => {
        sliderWrap.classList.remove("dragging");
    });
}

// Xác nhận độ khó và bắt đầu chơi

confirmButton.addEventListener("click", async () => {

    if (!modes[currentMode]?.game) {
        return;
    }

    const level = levels[
        getLevelIndex(Number(range.value))
    ];

    const mode = currentMode;

    selectedLevel = level.key;

    confirmButton.disabled = true;
    range.disabled = true;

    confirmButton.textContent = "Đang tải...";
    levelStatus.textContent = "";

    try {

        // Tải dữ liệu theo chế độ chơi
        const questions = mode === "fill"
            ? await loadFillQuestions(level.key)
            : await loadGuessQuestions(level.key);

        // Ngăn mở game nếu đã chuyển màn hình
        if (
            currentMode !== mode ||
            selectedLevel !== level.key
        ) {
            return;
        }

        // Cập nhật bộ câu hỏi
        gameQuestions[mode] = questions;

    } catch (error) {

        if (currentMode === mode) {
            levelStatus.textContent =
                "Chưa tải được câu hỏi. Bạn thử lại nhé!";
        }

        console.error(error);

        return;

    } finally {

        confirmButton.disabled = false;
        range.disabled = false;

        confirmButton.textContent = "Xác nhận";
    }

    startGame(level);
});
// ========================================
// CHỨC NĂNG MÀN HÌNH CHƠI
// ========================================

const gameScreen =
    document.getElementById("game-screen");

const gamePlay =
    document.getElementById("game-play");

const gameFinish =
    document.getElementById("game-finish");

const gameAnswer =
    document.getElementById("game-answer");

const checkButton =
    document.getElementById("check-answer");

const nextButton =
    document.getElementById("next-question");

const gameFeedback =
    document.getElementById("game-feedback");

const gameQuestion =
    document.getElementById("game-question");

const gameSpeech =
    document.getElementById("game-speech");

// Dữ liệu mẫu phục vụ kiểm thử giao diện.
// Sẽ thay bằng dữ liệu của nhóm khi tích hợp.

// Dữ liệu mẫu phục vụ kiểm thử giao diện
// Mỗi chế độ gồm 10 câu hỏi

const gameQuestions = {

    // Chế độ Đoán ngôn từ
    guess: [
        {
            prompt: "Khi hưởng thành quả, hãy nhớ đến người đã tạo ra thành quả ấy. (Hình ảnh dòng nước)",
            answer: "Uống nước nhớ nguồn"
        },
        {
            prompt: "Kiên trì mài giũa thì việc khó đến đâu cũng có thể thành công.",
            answer: "Có công mài sắt, có ngày nên kim"
        },
        {
            prompt: "Người có hoàn cảnh tốt hơn nên giúp đỡ người gặp khó khăn. (Hình ảnh chiếc lá)",
            answer: "Lá lành đùm lá rách"
        },
        {
            prompt: "Khi được hưởng trái ngọt, phải nhớ ơn người đã vun trồng.",
            answer: "Ăn quả nhớ kẻ trồng cây"
        },
        {
            prompt: "Đi nhiều nơi sẽ giúp chúng ta mở rộng hiểu biết.",
            answer: "Đi một ngày đàng, học một sàng khôn"
        },
        {
            prompt: "Những người có cùng hoàn cảnh khó khăn thường thương yêu và giúp đỡ nhau.",
            answer: "Đồng bệnh tương lân"
        },
        {
            prompt: "Dù gặp nhiều khó khăn vẫn giữ gìn phẩm chất và lòng tự trọng.",
            answer: "Đói cho sạch, rách cho thơm"
        },
        {
            prompt: "Môi trường sống và những người xung quanh có thể ảnh hưởng đến tính cách của chúng ta.",
            answer: "Gần mực thì đen, gần đèn thì sáng"
        },
        {
            prompt: "Chỉ khi gặp hoạn nạn mới biết ai là người bạn thực sự.",
            answer: "Hoạn nạn mới biết bạn hiền"
        },
        {
            prompt: "Một người khó làm nên việc lớn nhưng nhiều người đoàn kết sẽ tạo nên sức mạnh. (Hình ảnh ba cây)",
            answer: "Một cây làm chẳng nên non, ba cây chụm lại nên hòn núi cao"
        }
    ],

    // Chế độ Điền từ còn thiếu
    fill: [
        {
            prompt: "Uống nước nhớ ",
            answer: "nguồn"
        },
        {
            prompt: "Có công mài sắt, có ngày nên ",
            answer: "kim"
        },
        {
            prompt: "Lá lành đùm lá ",
            answer: "rách"
        },
        {
            prompt: "Ăn quả nhớ kẻ trồng ",
            answer: "cây"
        },
        {
            prompt: "Đi một ngày đàng, học một sàng ",
            answer: "khôn"
        },
        {
            prompt: "Thất bại là mẹ thành ",
            answer: "công"
        },
        {
            prompt: "Đói cho sạch, rách cho ",
            answer: "thơm"
        },
        {
            prompt: "Gần mực thì đen, gần đèn thì ",
            answer: "sáng"
        },
        {
            prompt: "Tốt gỗ hơn tốt nước ",
            answer: "sơn"
        },
        {
            prompt: "Có chí thì ",
            answer: "nên"
        }
    ]
};
let currentQuestionIndex = 0;
let answerGiven = false;
let correctCount = 0;
// ========================================
// QUẢN LÝ THỜI GIAN TRÒ CHƠI
// ========================================

const gameTimer =
    document.getElementById("game-timer");

const timerValue =
    document.getElementById("timer-value");

// Thời gian tương ứng từng độ khó
const timeLimits = {
    easy: 60,
    medium: 50,
    hard: 45
};

let timerInterval = null;
let timeRemaining = 0;
let totalTime = 0;
let timerDeadline = 0;
// ==========================================
// QUẢN LÝ ĐIỂM THƯỞNG
// ==========================================

let totalPoints = 0;
// Thống kê trong một lượt chơi
let totalPlayTime = 0;
let questionStartTime = null;
let timeoutCount = 0;
// Mã định danh của lượt chơi hiện tại
let currentGameId = null;
let usedHint = false;
// Số lượt gợi ý tối đa mỗi ván
const MAX_HINTS = 3;

let hintsRemaining = MAX_HINTS;

const hintButton =
    document.getElementById("game-hint");

const hintCount =
    document.getElementById("hint-count");

const hintPanel =
    document.getElementById("game-hint-panel");

const hintText =
    document.getElementById("game-hint-text");
let pointsAnimationTimer = null;

const pointsBox =
    document.getElementById("game-points");

const pointsValue =
    document.getElementById("points-value");

const pointsPopup =
    document.getElementById("points-popup");

// Tự động tạo thanh tiến độ theo số câu hỏi
// Độ phức tạp thời gian: O(n)
// n là số câu hỏi trong lượt chơi

function createProgressBar() {

    const totalQuestions =
        gameQuestions[currentMode].length;

    const progressBar =
        gameScreen.querySelector(".game-steps");

    // Xóa thanh tiến độ của lượt chơi cũ
    progressBar.replaceChildren();

    // Cập nhật tổng số câu hỏi
    progressBar.setAttribute(
        "aria-valuemax",
        String(totalQuestions)
    );

    // Tạo từng đoạn tiến độ
    for (let i = 0; i < totalQuestions; i++) {

        const step = document.createElement("span");

        step.className = "game-step";

        progressBar.appendChild(step);
    }
}

// Bắt đầu lượt chơi
// ========================================
// LẤY DỮ LIỆU TRÒ CHƠI ĐIỀN TỪ TỪ API
// ========================================

async function loadFillQuestions(level) {

    const response = await fetch(
        `/api/game/fill/round?level=${encodeURIComponent(level)}`
    );

    // Kiểm tra phản hồi từ máy chủ
    if (!response.ok) {
        throw new Error(
            "Không thể tải câu hỏi. Vui lòng thử lại."
        );
    }

    const data = await response.json();

    // Kiểm tra tính hợp lệ của dữ liệu
    if (
        data.mode !== "fill" ||
        data.level !== level ||
        !Array.isArray(data.questions) ||
        data.questions.length !== 10
    ) {
        throw new Error(
            "Dữ liệu câu hỏi không hợp lệ."
        );
    }

    // Chuyển đổi dữ liệu phù hợp với giao diện
    return data.questions.map(item => {

        if (
            typeof item.question !== "string" ||
            !Array.isArray(item.answers) ||
            item.answers.length === 0 ||
            typeof item.full_text !== "string"
        ) {
            throw new Error(
                "Câu hỏi thiếu dữ liệu."
            );
        }

        return {
            id: item.id,
            prompt: item.question,
            answer: item.answers.join(" "),
            answers: item.answers,
            fullText: item.full_text
        };
    });
}
// ========================================
// LẤY DỮ LIỆU TRÒ CHƠI ĐOÁN NGÔN TỪ
// ========================================

async function loadGuessQuestions(level) {

    const response = await fetch(
        `/api/game/guess/round?level=${encodeURIComponent(level)}`
    );

    // Kiểm tra phản hồi từ máy chủ
    if (!response.ok) {
        throw new Error(
            "Không thể tải câu hỏi Đoán ngôn từ."
        );
    }

    const data = await response.json();

    // Kiểm tra dữ liệu trả về
    if (
        data.mode !== "guess" ||
        data.level !== level ||
        !Array.isArray(data.questions) ||
        data.questions.length !== 10
    ) {
        throw new Error(
            "Dữ liệu câu hỏi không hợp lệ."
        );
    }

    // Chuyển dữ liệu API sang cấu trúc giao diện
    return data.questions.map(item => {

        if (
            typeof item.question !== "string" ||
            !item.question.trim() ||
            typeof item.answer !== "string" ||
            !item.answer.trim()
        ) {
            throw new Error(
                "Câu hỏi hoặc đáp án bị thiếu."
            );
        }

        return {
            id: item.id,
            prompt: item.question,
            answer: item.answer
        };
    });
}
// ========================================
// CẬP NHẬT GIAO DIỆN ĐỒNG HỒ
// ========================================

function updateTimerDisplay() {

    timerValue.textContent = timeRemaining;

    // Tính góc còn lại của vòng tròn
    const angle =
        totalTime > 0
            ? (timeRemaining / totalTime) * 360
            : 0;

    gameTimer.style.setProperty(
        "--timer-angle",
        angle + "deg"
    );

    // Xóa trạng thái cảnh báo cũ
    gameTimer.classList.remove(
        "warning",
        "urgent",
        "expired"
    );

    // Thay đổi màu theo thời gian
    if (timeRemaining <= 0) {

        gameTimer.classList.add("expired");

    } else if (timeRemaining <= 5) {

        gameTimer.classList.add("urgent");

    } else if (timeRemaining <= 10) {

        gameTimer.classList.add("warning");
    }
}


// ========================================
// DỪNG ĐỒNG HỒ
// ========================================

function stopGameTimer() {

    clearInterval(timerInterval);

    timerInterval = null;
    timerDeadline = 0;

    // Dừng hiệu ứng rung
    gameTimer.classList.remove("urgent");
}


// ========================================
// XỬ LÝ KHI HẾT THỜI GIAN
// ========================================

function handleTimeUp() {

    if (
        answerGiven ||
        gameScreen.hidden ||
        gamePlay.hidden
    ) {
        return;
    }

    // Ghi nhận câu hỏi hết thời gian
    timeoutCount++;

    recordQuestionTime();

    stopGameTimer();

    timeRemaining = 0;

    updateTimerDisplay();

    answerGiven = true;
    updateHintButton();
    hintPanel.hidden = true;

    const question =
        gameQuestions[currentMode][currentQuestionIndex];

    // Chuyển sang biểu cảm buồn
    gameScreen.dataset.mood = "wrong";

    gameSpeech.textContent =
        "Ôi, hết giờ mất rồi!";

    // Hiển thị đáp án
    showGameFeedback(
        "⏰ Hết thời gian!",
        "Đáp án đúng: " + question.answer,
        false
    );

    // Khóa câu trả lời
    gameAnswer.disabled = true;
    checkButton.disabled = true;

    // Cho phép chuyển câu tiếp theo
    nextButton.disabled = false;
}

// ==========================================
// GHI NHẬN THỜI GIAN TRẢ LỜI
// ==========================================

function recordQuestionTime() {

    if (questionStartTime === null) {
        return;
    }

    const elapsed =
        (performance.now() - questionStartTime) / 1000;

    // Không vượt quá giới hạn của câu hỏi
    totalPlayTime += Math.min(
        elapsed,
        totalTime
    );

    // Tránh ghi nhận hai lần
    questionStartTime = null;
}
// ========================================
// BẮT ĐẦU ĐẾM NGƯỢC
// ========================================

function startGameTimer() {

    // Hủy bộ đếm của câu trước
    stopGameTimer();

    totalTime = timeLimits[selectedLevel] ?? 60;

    timeRemaining = totalTime;
    // Ghi nhận thời điểm bắt đầu câu hỏi
    questionStartTime = performance.now();

    // Xác định thời điểm kết thúc
    timerDeadline =
        performance.now() + totalTime * 1000;

    updateTimerDisplay();

    timerInterval = setInterval(() => {

        // Dừng khi đã thoát hoặc trả lời
        if (
            gameScreen.hidden ||
            gamePlay.hidden ||
            answerGiven
        ) {
            stopGameTimer();
            return;
        }

        // Tính thời gian thực tế còn lại
        const remaining = Math.max(
            0,
            Math.ceil(
                (timerDeadline - performance.now()) / 1000
            )
        );

        // Chỉ cập nhật khi số giây thay đổi
        if (remaining !== timeRemaining) {

            timeRemaining = remaining;

            updateTimerDisplay();

            // Cảnh báo người chơi
            if (timeRemaining === 5) {

                gameSpeech.textContent =
                    "Nhanh lên nào!";
            }
        }

        // Khi hết thời gian
        if (timeRemaining <= 0) {
            handleTimeUp();
        }

    }, 100);
}
// ==========================================
// TÍNH ĐIỂM THEO TỐC ĐỘ TRẢ LỜI
// ==========================================

function calculateQuestionPoints() {

    const basePoints = 100;

    // Tỷ lệ thời gian còn lại
    const timeRatio = totalTime > 0
        ? Math.min(1, Math.max(
            0, timeRemaining / totalTime
        ))
        : 0;

    // Giảm thưởng nếu đã sử dụng gợi ý
    const hintFactor = usedHint ? 0.5 : 1;

    // Điểm thưởng tối đa 50
    const speedBonus = Math.round(
        50 * timeRatio * hintFactor
    );

    return basePoints + speedBonus;
}


// ==========================================
// CẬP NHẬT VÀ HIỆU ỨNG CỘNG ĐIỂM
// ==========================================

function addGamePoints(points) {

    totalPoints += points;

    // Cập nhật tổng điểm
    pointsValue.textContent = totalPoints;

    // Xóa hiệu ứng trước đó
    clearTimeout(pointsAnimationTimer);

    pointsBox.classList.remove("earned");
    pointsPopup.classList.remove("show");

    // Hiển thị số điểm nhận được
    pointsPopup.textContent = "+" + points;

    // Cho phép chạy lại hiệu ứng CSS
    void pointsBox.offsetWidth;

    pointsBox.classList.add("earned");
    pointsPopup.classList.add("show");

    // Kết thúc hiệu ứng
    pointsAnimationTimer = setTimeout(() => {

        pointsBox.classList.remove("earned");
        pointsPopup.classList.remove("show");

        pointsPopup.textContent = "";

    }, 1400);
}


// ==========================================
// ĐẶT LẠI ĐIỂM KHI BẮT ĐẦU LƯỢT MỚI
// ==========================================

function resetGamePoints() {

    totalPoints = 0;
    usedHint = false;

    clearTimeout(pointsAnimationTimer);

    pointsValue.textContent = "0";
    pointsPopup.textContent = "";

    pointsBox.classList.remove("earned");
    pointsPopup.classList.remove("show");
}
// ==========================================
// TẠO GỢI Ý TỪ ĐÁP ÁN
// ==========================================

// ==========================================
// TẠO GỢI Ý THEO ĐỘ DÀI TỪ
// ==========================================

function generateGameHint(answer) {

    const words = normalizeFillAnswer(answer)
        .normalize("NFC")
        .split(/\s+/)
        .filter(Boolean);

    const hints = words.map(word => {

        const letters = Array.from(word);

        const firstLetter = letters[0];

        const hiddenLetters =
            " _".repeat(letters.length - 1);

        return firstLetter + hiddenLetters;
    });

    return hints.join("    ");
}


// ==========================================
// CẬP NHẬT TRẠNG THÁI NÚT GỢI Ý
// ==========================================

function updateHintButton() {

    hintCount.textContent =
        `${hintsRemaining}/${MAX_HINTS}`;

    hintButton.disabled =
        hintsRemaining <= 0 ||
        usedHint ||
        answerGiven;
}


// ==========================================
// XỬ LÝ KHI NGƯỜI CHƠI SỬ DỤNG GỢI Ý
// ==========================================

function useGameHint() {

    if (
        hintsRemaining <= 0 ||
        usedHint ||
        answerGiven ||
        gameScreen.hidden ||
        gamePlay.hidden
    ) {
        return;
    }

    // Không cho sử dụng khi hết giờ
    if (
        timerDeadline > 0 &&
        performance.now() >= timerDeadline
    ) {
        handleTimeUp();
        return;
    }

    const question =
        gameQuestions[currentMode][currentQuestionIndex];

    // Đánh dấu đã sử dụng gợi ý
    usedHint = true;

    hintsRemaining--;

    // Tạo nội dung gợi ý
    hintText.textContent =
        generateGameHint(question.answer);

    // Hiển thị khung gợi ý
    hintPanel.hidden = false;

    // Linh vật động viên người chơi
    gameSpeech.textContent =
        "Mình bật mí một chút nha!";

    updateHintButton();

    gameAnswer.focus({
        preventScroll: true
    });
}


// Sự kiện nhấn nút gợi ý

hintButton.addEventListener("click", useGameHint);
function startGame(level) {
    // Tạo mã riêng cho mỗi lượt chơi
currentGameId = crypto.randomUUID();

    currentQuestionIndex = 0;
    answerGiven = false;
    correctCount = 0;
    // Đặt lại điểm thưởng cho lượt chơi mới
    resetGamePoints();
    // Đặt lại thống kê lượt chơi
    totalPlayTime = 0;
    questionStartTime = null;
    timeoutCount = 0;
    // Khôi phục số lượt gợi ý
    hintsRemaining = MAX_HINTS;

    levelSelector.hidden = true;
    modeInfo.hidden = true;
    gameScreen.hidden = false;

    const difficultyBadge =
        document.getElementById("game-difficulty");

    const difficultyIcons = {
    easy: "🌱",
    medium: "⚡",
    hard: "🔥"
};

difficultyBadge.textContent =
    difficultyIcons[level.key] + " " + level.name;
    difficultyBadge.style.background = level.soft;
    difficultyBadge.style.color = level.accent;

    createProgressBar();

    renderGameQuestion();

    window.scrollTo({
        top: 0,
        behavior: "smooth"
    });
}


// Hiển thị câu hỏi hiện tại

function renderGameQuestion() {
    
    // Đặt lại trạng thái gợi ý của câu mới
    usedHint = false;

    const questions = gameQuestions[currentMode];

    const question = questions[currentQuestionIndex];

    answerGiven = false;

    gamePlay.hidden = false;
    gameFinish.hidden = true;

    // Đặt lại biểu cảm của mèo
    gameScreen.dataset.mood = "thinking";

    gameSpeech.textContent =
        "Bạn đoán được không?";

    // Cập nhật tiến độ
    document.getElementById("game-round-label")
        .textContent =
        `Câu ${currentQuestionIndex + 1} / ${questions.length}`;

    const progressBar =
        gameScreen.querySelector(".game-steps");

    progressBar.setAttribute(
        "aria-valuenow",
        String(currentQuestionIndex + 1)
    );

    document.querySelectorAll(".game-step")
        .forEach((step, index) => {

            step.classList.toggle(
                "active",
                index === currentQuestionIndex
            );

            step.classList.toggle(
                "past",
                index < currentQuestionIndex
            );
        });

    // Chế độ Đoán ngôn từ
    if (currentMode === "guess") {

        document.getElementById("game-icon")
            .textContent = "🧩";

        document.getElementById("game-clue-kind")
            .textContent = "Gợi ý ý nghĩa";

        gameQuestion.textContent = question.prompt;

        gameAnswer.placeholder =
            "Nhập thành ngữ, tục ngữ...";

    } else {

        // Chế độ Điền từ còn thiếu

        document.getElementById("game-icon")
            .textContent = "✏️";

        document.getElementById("game-clue-kind")
            .textContent = "Điền từ còn thiếu";

        // Xóa nội dung câu hỏi trước
gameQuestion.replaceChildren();

// Tách câu thành các phần tại vị trí bị ẩn
const parts = question.prompt.split("___");

// Hiển thị từng phần của câu hỏi
parts.forEach((part, index) => {

    gameQuestion.appendChild(
        document.createTextNode(part)
    );

    // Tạo ô trống tại đúng vị trí
    if (index < parts.length - 1) {

        const blank = document.createElement("span");

        blank.className = "game-blank";
        blank.textContent = "···";

        blank.setAttribute(
            "aria-label",
            `Chỗ trống thứ ${index + 1}`
        );

        gameQuestion.appendChild(blank);
    }
});

// Hướng dẫn nhập đáp án theo số từ
const blankCount = question.answers.length;

gameAnswer.placeholder =
    blankCount === 1
        ? "Nhập từ còn thiếu..."
        : `Nhập ${blankCount} từ theo thứ tự, cách nhau bằng dấu cách...`;
    }

    // Đặt lại ô nhập đáp án

    gameAnswer.value = "";
    gameAnswer.disabled = false;

    checkButton.disabled = false;
    nextButton.disabled = true;

    gameFeedback.hidden = true;

    gameFeedback.classList.remove("correct");

    nextButton.textContent =
        currentQuestionIndex === questions.length - 1
            ? "Hoàn thành →"
            : "Câu tiếp theo →";
    // Bắt đầu đếm ngược cho câu hỏi mới
    // Đặt lại khung gợi ý
    usedHint = false;

    hintPanel.hidden = true;

    hintText.textContent = "";

    updateHintButton();
    // Bắt đầu đếm ngược cho câu hỏi mới
    startGameTimer();
    }


// Chuẩn hóa chuỗi để so sánh đáp án.
// Không phân biệt chữ hoa/thường,
// khoảng trắng dư thừa và một số dấu câu.

function normalizeAnswer(text) {

    return text
        .normalize("NFC")
        .toLowerCase()
        .replace(/[,!.?;:]/g, " ")
        .replace(/\s+/g, " ")
        .trim();
}


// Hiển thị thông báo

function showGameFeedback(title, message, correct) {

    document.getElementById("feedback-title")
        .textContent = title;

    document.getElementById("feedback-text")
        .textContent = message;

    gameFeedback.classList.toggle(
        "correct",
        correct
    );

    gameFeedback.hidden = false;
}


// Kiểm tra đáp án
// ========================================
// CHUẨN HÓA ĐÁP ÁN ĐIỀN TỪ
// ========================================

function normalizeFillAnswer(text) {

    return text

        // Chuẩn hóa Unicode tiếng Việt
        .normalize("NFC")

        // Không phân biệt chữ hoa, chữ thường
        .toLocaleLowerCase("vi-VN")

        // Loại bỏ ảnh hưởng của dấu câu
        .replace(/[.,!?;:…“”"‘’'()]/gu, " ")

        // Loại bỏ khoảng trắng đầu và cuối
        .trim()

        // Gộp nhiều khoảng trắng thành một
        .replace(/\s+/gu, " ");
}
function checkGameAnswer() {

    if (answerGiven || gameScreen.hidden) {
        return;
    }
    // Không nhận đáp án khi đã hết thời gian
if (
    timerDeadline > 0 &&
    performance.now() >= timerDeadline
) {
    handleTimeUp();
    return;
}

    // Chọn cách chuẩn hóa theo từng trò chơi
const normalize = currentMode === "fill"
    ? normalizeFillAnswer
    : normalizeAnswer;

const userAnswer =
    normalize(gameAnswer.value);

    // Kiểm tra ô nhập trống

    if (!userAnswer) {

        showGameFeedback(
            "Chưa nhập đáp án",
            "Bạn hãy nhập câu trả lời trước nhé.",
            false
        );

        gameAnswer.focus();

        return;
    }

    const question =
        gameQuestions[currentMode][currentQuestionIndex];

    const correctAnswer =
        normalize(question.answer);

    // So sánh hai chuỗi đã chuẩn hóa

    const isCorrect =
    userAnswer === correctAnswer;

// Ghi nhận thời gian còn lại
if (timerDeadline > 0) {

    timeRemaining = Math.max(
        0,
        Math.ceil(
            (timerDeadline - performance.now()) / 1000
        )
    );

    updateTimerDisplay();
}

answerGiven = true;
updateHintButton();
hintPanel.hidden = true;


// Ghi nhận thời gian thực tế trả lời
recordQuestionTime();

// Dừng đồng hồ sau khi trả lời
stopGameTimer();

    if (isCorrect) {
        correctCount++;
        
        // Tính điểm theo thời gian còn lại
        const earnedPoints = calculateQuestionPoints();

        // Cộng điểm và chạy hiệu ứng
        addGamePoints(earnedPoints);

        // Mèo vui vẻ

        gameScreen.dataset.mood = "correct";

        gameSpeech.textContent =
            "Giỏi quá đi!";

        showGameFeedback(
        "Chính xác! ✨",
        `Bạn đã tìm ra đáp án và nhận được +${earnedPoints} điểm!`,
        true
        );

    } else {

        // Mèo động viên người chơi

        gameScreen.dataset.mood = "wrong";

        gameSpeech.textContent =
            "Không sao, cố lên!";

        showGameFeedback(
            "Chưa đúng rồi.",
            "Đáp án đúng: " + question.answer,
            false
        );
    }

    // Không cho trả lời lại cùng một câu

    checkButton.disabled = true;
    gameAnswer.disabled = true;

    nextButton.disabled = false;
}


// Khi bấm Kiểm tra đáp án

checkButton.addEventListener("click", checkGameAnswer);


// Khi người chơi nhấn Enter

gameAnswer.addEventListener("keydown", event => {

    if (event.key === "Enter" && !event.isComposing) {

        event.preventDefault();

        checkGameAnswer();
    }
});


// Chuyển sang câu hỏi tiếp theo

nextButton.addEventListener("click", () => {

    if (!answerGiven) {
        return;
    }

    const questions = gameQuestions[currentMode];

    if (currentQuestionIndex < questions.length - 1) {

        currentQuestionIndex++;

        renderGameQuestion();

        gameAnswer.focus({ preventScroll: true });

    } else {

        showGameResult();
    }
});


// Chơi lại với bộ câu hỏi mới

document.getElementById("replay-game")
    .addEventListener("click", async function () {

        const level = levels.find(
            item => item.key === selectedLevel
        );

        if (!level || !modes[currentMode]?.game) {
            return;
        }

        const mode = currentMode;

        const originalText = this.textContent;

        this.disabled = true;
        this.textContent = "Đang tải...";

        try {

            // Tải bộ câu hỏi mới
            const questions = mode === "fill"
                ? await loadFillQuestions(level.key)
                : await loadGuessQuestions(level.key);

            if (
                currentMode !== mode ||
                selectedLevel !== level.key ||
                gameFinish.hidden
            ) {
                return;
            }

            gameQuestions[mode] = questions;

        } catch (error) {

            console.error(error);

            if (currentMode === mode) {
                alert(
                    "Chưa tải được câu hỏi mới. Bạn thử lại nhé!"
                );
            }

            return;

        } finally {

            this.disabled = false;
            this.textContent = originalText;
        }

        startGame(level);
    });
// ==========================================
// CHUYỂN THỜI GIAN SANG PHÚT VÀ GIÂY
// ==========================================

function formatGameTime(seconds) {

    const roundedSeconds = Math.round(seconds);

    const minutes = Math.floor(
        roundedSeconds / 60
    );

    const remainingSeconds =
        roundedSeconds % 60;

    return (
        String(minutes).padStart(2, "0") +
        ":" +
        String(remainingSeconds).padStart(2, "0")
    );
}
// ==========================================
// HIỆU ỨNG ĐẾM ĐIỂM TĂNG DẦN
// ==========================================

let resultAnimationFrame = null;

function animateResultPoints(finalPoints) {

    const element =
        document.getElementById("result-total-points");

    cancelAnimationFrame(resultAnimationFrame);

    const duration = 1200;

    const startTime = performance.now();

    element.textContent = "0";

    // Hỗ trợ người dùng giảm chuyển động
    if (
        window.matchMedia(
            "(prefers-reduced-motion: reduce)"
        ).matches
    ) {
        element.textContent =
            finalPoints.toLocaleString("vi-VN");

        return;
    }

    function updatePoints(currentTime) {

        const progress = Math.min(
            Math.max((currentTime - startTime) / duration, 0),
            1
        );

        // Tăng nhanh lúc đầu, chậm dần khi kết thúc
        const easing =
            1 - Math.pow(1 - progress, 3);

        const currentPoints = Math.round(
            finalPoints * easing
        );

        element.textContent =
            currentPoints.toLocaleString("vi-VN");

        if (progress < 1) {

            resultAnimationFrame =
                requestAnimationFrame(updatePoints);
        }
    }

    resultAnimationFrame =
        requestAnimationFrame(updatePoints);
}
// Hiển thị kết quả lượt chơi

function showGameResult() {
    // Dừng đồng hồ khi kết thúc lượt chơi
    stopGameTimer();

    const totalQuestions =
        gameQuestions[currentMode].length;

    const score = Math.round(
        correctCount / totalQuestions * 10
    );
    // ==========================================
// THỐNG KÊ KẾT QUẢ LƯỢT CHƠI
// ==========================================

// Số câu trả lời sai, không gồm hết giờ
const wrongCount =
    totalQuestions - correctCount - timeoutCount;

// Tỷ lệ chính xác
const accuracy = Math.round(
    correctCount / totalQuestions * 100
);

// Tổng số lượt gợi ý đã sử dụng
const usedHints =
    MAX_HINTS - hintsRemaining;

// Hiển thị số câu đúng
document.getElementById("result-correct")
    .textContent = correctCount;

// Hiển thị số câu sai
document.getElementById("result-wrong")
    .textContent = wrongCount;

// Hiển thị tỷ lệ chính xác
document.getElementById("result-accuracy")
    .textContent = accuracy + "%";

// Hiển thị số câu hết giờ
document.getElementById("result-timeout")
    .textContent = timeoutCount;

// Hiển thị tổng thời gian
document.getElementById("result-time")
    .textContent = formatGameTime(totalPlayTime);

// Hiển thị số lượt gợi ý
document.getElementById("result-hints")
    .textContent = `${usedHints}/${MAX_HINTS}`;

    const resultCat =
        document.getElementById("result-cat");

    const resultMessage =
        document.getElementById("game-result-message");

    document.getElementById("game-score")
        .textContent = score + "/10";

    document.getElementById("game-result-summary")
        .textContent =
        `Bạn đã trả lời đúng ${correctCount}/${totalQuestions} câu.`;

    if (score >= 9) {

        resultCat.src =
            "/static/images/score-high.webp";

        resultCat.alt = "Mèo thả tim";

        resultMessage.textContent =
            "Bạn xuất sắc quá đi!";

    } else if (score >= 6) {

        resultCat.src =
            "/static/images/score-medium.jpg";

        resultCat.alt = "Mèo nháy mắt";

        resultMessage.textContent =
            "Làm tốt lắm!";

    } else {

        resultCat.src =
            "/static/images/score-low.jpg";

        resultCat.alt = "Mèo đang suy nghĩ";

        resultMessage.textContent =
            "Cố thêm chút nữa nha!";
    }

    gamePlay.hidden = true;
gameFinish.hidden = false;

answerGiven = false;

// Chạy hiệu ứng tổng điểm thưởng
animateResultPoints(totalPoints);
// ==========================================
// TỰ ĐỘNG LƯU LỊCH SỬ LƯỢT CHƠI
// ==========================================

const gameResult = {

    // Thông tin lượt chơi
    id: currentGameId,

    playedAt: new Date().toISOString(),

    mode: currentMode,

    level: selectedLevel,

    // Thống kê câu hỏi
    totalQuestions: totalQuestions,

    correct: correctCount,

    wrong: wrongCount,

    timeout: timeoutCount,

    accuracy: accuracy,

    // Điểm số
    score: score,

    points: totalPoints,

    // Thời gian trả lời thực tế
    duration: Number(totalPlayTime.toFixed(2)),

    // Số lượt gợi ý
    hintsUsed: usedHints
};

// Lưu vào trình duyệt
const saved = saveGameHistory(gameResult);

if (!saved) {

    console.warn(
        "Lượt chơi chưa được lưu vào lịch sử."
    );
}
}

    showScreen("home");