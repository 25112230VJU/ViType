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
    currentMode = mode;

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
        modeInfo.hidden = selectedMode.game;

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

// Xác nhận độ khó
confirmButton.addEventListener("click", () => {

    if (!modes[currentMode]?.game) {
        return;
    }

    const level = levels[
        getLevelIndex(Number(range.value))
    ];

    selectedLevel = level.key;

    levelStatus.textContent =
        "Đã chọn mức " + level.name.toLowerCase() + "!";
});

showScreen("home");