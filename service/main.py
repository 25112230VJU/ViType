import re
import random
from copy import copy
from collections import Counter
from typing import Literal
from core.vietnamese_ime import process_telex, process_vni
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from core.word_suggestion import engine
from core.suggest import SpellChecker
app = FastAPI(title="ViType")

BASE_DIR = Path(__file__).resolve().parent.parent
# Khởi tạo bộ kiểm tra chính tả một lần
spell_checker = SpellChecker.from_json(
    BASE_DIR / "data" / "word_freq.json"
)

app.mount(
    "/static",
    StaticFiles(directory=BASE_DIR / "web" / "static"),
    name="static"
)


@app.get("/")
def home():
    return FileResponse(BASE_DIR / "web" / "index.html")


@app.get("/api/health")
def health_check():
    return {"status": "ok", "message": "ViType is running"}

# ========================================
# API GỢI Ý TỪ - TRIE
# ========================================

# Cấu trúc dữ liệu đầu vào

class SuggestionRequest(BaseModel):
    prefix: str = Field(max_length=100)
    top_k: int = Field(default=5, ge=1, le=5)


# Nhận tiền tố và trả về danh sách gợi ý

@app.post("/api/suggest")
def suggest_words(request: SuggestionRequest):

    # Loại bỏ khoảng trắng dư thừa
    prefix = request.prefix.strip()

    # Không xử lý khi chưa nhập nội dung
    if not prefix:
        return {
            "prefix": "",
            "suggestions": []
        }

    # Gọi thuật toán Trie của Phương
    suggestions = engine.suggest_words(
        prefix,
        top_k=request.top_k
    )

    # Trả kết quả về giao diện
    return {
        "prefix": prefix,
        "suggestions": suggestions
    }
    # ========================================
# API DỰ ĐOÁN TỪ TIẾP THEO - BIGRAM
# ========================================

# Cấu trúc dữ liệu đầu vào

class PredictionRequest(BaseModel):
    last_word: str = Field(max_length=100)
    top_k: int = Field(default=5, ge=1, le=5)


# Dự đoán từ tiếp theo

@app.post("/api/predict")
def predict_next_word(request: PredictionRequest):

    # Loại bỏ khoảng trắng dư thừa
    last_word = request.last_word.strip()

    # Kiểm tra dữ liệu đầu vào
    if not last_word:
        return {
            "last_word": "",
            "suggestions": []
        }

    # Gọi mô hình Bigram của Phương
    suggestions = engine.predict_next_word(
        last_word,
        top_k=request.top_k
    )

    # Trả kết quả về giao diện
    return {
        "last_word": last_word,
        "suggestions": suggestions
    }

# ==============================
# API học từ mới
# ==============================

class LearnWordRequest(BaseModel):
    phrase: str = Field(min_length=1, max_length=100)


@app.post("/api/learn")
def learn_word(request: LearnWordRequest):
    phrase = " ".join(request.phrase.split())

    if not phrase or not any(char.isalpha() for char in phrase):
        raise HTTPException(
            status_code=400,
            detail="Vui lòng nhập từ hoặc cụm từ hợp lệ."
        )

    engine.learn_new_word(phrase)

    return {
        "success": True,
        "phrase": phrase,
        "message": "Đã học từ mới thành công."
    }
# ==========================================
# API KIỂM TRA CHÍNH TẢ
# ==========================================

class SpellCheckRequest(BaseModel):
    text: str = Field(max_length=5000)


@app.post("/api/spell-check")
def check_spelling(request: SpellCheckRequest):
    text = request.text

    if not text.strip():
        return {
            "total_errors": 0,
            "errors": []
        }

    errors = spell_checker.check_text(text, k=3)

    # Quy đổi vị trí ký tự sang UTF-16
    # để đồng bộ với textarea trong JavaScript
    offsets = [0]

    for char in text:
        offsets.append(
            offsets[-1] + (2 if ord(char) > 0xFFFF else 1)
        )

    for error in errors:
        error["start"] = offsets[error["start"]]
        error["end"] = offsets[error["end"]]

    return {
        "total_errors": len(errors),
        "errors": errors
    }
# ==========================================
# API CHUYỂN ĐỔI KIỂU GÕ TELEX / VNI
# ==========================================

class ConvertRequest(BaseModel):
    text: str = Field(min_length=1, max_length=50000)
    mode: Literal["telex", "vni"]


@app.post("/api/convert")
def convert_typing(request: ConvertRequest):
    """Chuyển đổi văn bản Telex/VNI sang tiếng Việt."""

    # Lựa chọn thuật toán chuyển đổi
    converter = (
        process_telex
        if request.mode == "telex"
        else process_vni
    )

    # Xử lý từng từ, giữ nguyên dấu câu,
    # khoảng trắng và ký tự xuống dòng
    converted = re.sub(
        r"\b[A-Za-z][A-Za-z0-9]*\b",
        lambda match: converter(match.group(0)),
        request.text
    )

    # Trả kết quả cho giao diện
    return {
        "original": request.text,
        "converted": converted,
        "mode": request.mode,
        "changed": converted != request.text
    }
# ==========================================
# API TRÒ CHƠI ĐIỀN TỪ CÒN THIẾU
# ==========================================

@app.get("/api/game/fill")
def get_fill_question(
    level: Literal["easy", "medium", "hard"] = "easy"
):
    """Lấy một câu hỏi điền từ theo độ khó."""

    # Ánh xạ độ khó giao diện sang dữ liệu
    level_mapping = {
        "easy": "basic",
        "medium": "intermediate",
        "hard": "advanced"
    }

    data_level = level_mapping[level]

    # Kiểm tra dữ liệu đúng cấp độ
    if not engine.get_game_idioms(data_level):
        raise HTTPException(
            status_code=404,
            detail="Chưa có câu hỏi cho cấp độ này."
        )

    # Sử dụng hàm sinh câu hỏi có sẵn
    question = engine.generate_fill_in_blank(
        data_level
    )

    if question is None:
        raise HTTPException(
            status_code=404,
            detail="Không thể tạo câu hỏi."
        )

    return {
        "level": level,
        "question": question["question"],
        "answers": question["answers"],
        "full_text": question["full_text"]
    }

# ==========================================
# TẠO BỘ 10 CÂU HỎI ĐIỀN TỪ KHÔNG TRÙNG
# ==========================================

@app.get("/api/game/fill/round")
def get_fill_round(
    level: Literal["easy", "medium", "hard"] = "easy"
):
    """Tạo một lượt chơi gồm 10 câu hỏi khác nhau."""

    # Số câu hỏi trong mỗi lượt chơi
    question_count = 10

    # Ánh xạ cấp độ giao diện sang dữ liệu
    level_mapping = {
        "easy": "basic",
        "medium": "intermediate",
        "hard": "advanced"
    }

    data_level = level_mapping[level]

    # Lấy danh sách câu hỏi đúng độ khó
    idioms = engine.get_game_idioms(data_level)

    # Loại bỏ các câu trùng lặp bằng tập hợp Set
    unique_idioms = []
    seen = set()

    for item in idioms:
        text = item.get("text", "")

        normalized_text = (
            " ".join(text.casefold().split())
            .strip(".,!?;:")
        )

        if len(normalized_text.split()) < 2:
            continue

        if normalized_text not in seen:
            seen.add(normalized_text)
            unique_idioms.append(item)

    # Kiểm tra số lượng dữ liệu
    if len(unique_idioms) < question_count:
        raise HTTPException(
            status_code=400,
            detail="Không đủ 10 câu hỏi khác nhau."
        )

    # Fisher-Yates Shuffle một phần
    # Chọn ngẫu nhiên 10 câu không hoàn lại
    n = len(unique_idioms)

    for i in range(question_count):
        j = random.randrange(i, n)

        unique_idioms[i], unique_idioms[j] = (
            unique_idioms[j],
            unique_idioms[i]
        )

    selected_idioms = unique_idioms[:question_count]

    # Tạo danh sách câu hỏi cho lượt chơi
    questions = []

    # Tạo bản sao để không thay đổi dữ liệu engine gốc
    game_engine = copy(engine)

    for index, item in enumerate(selected_idioms):

        # Chỉ cho phép chọn câu đã được xáo trộn
        game_engine.idioms = [item]

        # Sử dụng hàm tạo câu hỏi của Phương
        question = game_engine.generate_fill_in_blank(
            data_level
        )

        if question is None:
            raise HTTPException(
                status_code=500,
                detail="Không thể tạo câu hỏi."
            )

        questions.append({
            "id": index + 1,
            "question": question["question"],
            "answers": question["answers"],
            "full_text": question["full_text"]
        })

    # Trả dữ liệu về giao diện
    return {
        "mode": "fill",
        "level": level,
        "total": len(questions),
        "questions": questions
    }

# ==========================================
# API TRÒ CHƠI ĐOÁN NGÔN TỪ
# ==========================================

@app.get("/api/game/guess/round")
def get_guess_round(
    level: Literal["easy", "medium", "hard"] = "easy"
):
    """Tạo 10 câu hỏi đoán thành ngữ từ ý nghĩa."""

    question_count = 10

    # Ánh xạ cấp độ giao diện sang dữ liệu
    level_mapping = {
        "easy": "basic",
        "medium": "intermediate",
        "hard": "advanced"
    }

    data_level = level_mapping[level]

    # Lấy dữ liệu đúng cấp độ
    idioms = engine.get_game_idioms(data_level)

    # Chuẩn hóa dữ liệu để kiểm tra trùng lặp
    def normalize_game_text(text):
        return " ".join(
            text.casefold().split()
        ).strip(".,!?;: ")

    # Đếm số lần xuất hiện của mỗi ý nghĩa
    meaning_counts = Counter(
        normalize_game_text(item.get("meaning") or "")
        for item in engine.idioms
    )

    valid_idioms = []
    seen_answers = set()

    # Lọc dữ liệu hợp lệ
    for item in idioms:

        text = (item.get("text") or "").strip()
        meaning = (item.get("meaning") or "").strip()

        normalized_text = normalize_game_text(text)
        normalized_meaning = normalize_game_text(meaning)

        # Bỏ qua câu thiếu dữ liệu
        if not normalized_text or not normalized_meaning:
            continue

        # Bỏ qua ý nghĩa bị trùng
        if meaning_counts[normalized_meaning] > 1:
            continue

        # Bỏ qua đáp án đã xuất hiện
        if normalized_text in seen_answers:
            continue

        seen_answers.add(normalized_text)

        valid_idioms.append({
            "text": text,
            "meaning": meaning
        })

    # Kiểm tra số lượng câu hỏi hợp lệ
    if len(valid_idioms) < question_count:
        raise HTTPException(
            status_code=400,
            detail="Không đủ 10 câu hỏi hợp lệ."
        )

    # Fisher-Yates Shuffle một phần
    # Chọn 10 câu hỏi ngẫu nhiên không hoàn lại
    n = len(valid_idioms)

    for i in range(question_count):

        j = random.randrange(i, n)

        valid_idioms[i], valid_idioms[j] = (
            valid_idioms[j],
            valid_idioms[i]
        )

    selected_idioms = valid_idioms[:question_count]

    # Tạo danh sách câu hỏi
    questions = []

    for index, item in enumerate(selected_idioms):

        questions.append({
            "id": index + 1,
            "question": item["meaning"],
            "answer": item["text"]
        })

    # Trả dữ liệu về giao diện
    return {
        "mode": "guess",
        "level": level,
        "total": len(questions),
        "questions": questions
    }
