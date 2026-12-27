// ==========================================
// VITYPE - QUẢN LÝ LỊCH SỬ TRÒ CHƠI
// ==========================================

const GAME_HISTORY_KEY = "vitype_game_history";

const MAX_GAME_HISTORY = 100;


// ==========================================
// ĐỌC LỊCH SỬ TỪ LOCALSTORAGE
// ==========================================

function getGameHistory() {

    try {

        const storedData =
            localStorage.getItem(GAME_HISTORY_KEY);

        if (!storedData) {
            return [];
        }

        const history = JSON.parse(storedData);

        if (!Array.isArray(history)) {

            console.warn(
                "Dữ liệu lịch sử không hợp lệ."
            );

            return [];
        }

        return history;

    } catch (error) {

        console.error(
            "Không thể đọc lịch sử trò chơi.",
            error
        );

        return [];
    }
}


// ==========================================
// LƯU KẾT QUẢ MỘT LƯỢT CHƠI
// ==========================================

function saveGameHistory(result) {

    try {

        const rawData =
            localStorage.getItem(GAME_HISTORY_KEY);

        const history = rawData === null
            ? []
            : JSON.parse(rawData);

        // Không ghi đè dữ liệu bị lỗi
        if (!Array.isArray(history)) {
            return false;
        }

        // Ngăn lưu trùng một lượt chơi
        const alreadySaved = history.some(
            item => item?.id === result.id
        );

        if (alreadySaved) {
            return true;
        }

        // Đưa kết quả mới nhất lên đầu
        history.unshift(result);

        // Chỉ giữ 100 lượt chơi gần nhất
        if (history.length > MAX_GAME_HISTORY) {

            history.length = MAX_GAME_HISTORY;
        }

        // Chuyển danh sách thành chuỗi JSON
        localStorage.setItem(
            GAME_HISTORY_KEY,
            JSON.stringify(history)
        );

        return true;

    } catch (error) {

        console.error(
            "Không thể lưu lịch sử trò chơi.",
            error
        );

        return false;
    }
}