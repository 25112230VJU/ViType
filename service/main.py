import re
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