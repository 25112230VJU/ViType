# ViType

Bài tập lớn Toán rời rạc - Nhóm 10 - Đề tài 34.

Website rèn luyện tiếng Việt thông qua trò chơi,
tích hợp gợi ý từ và kiểm tra chính tả.

## Công nghệ

- Python 3.13
- FastAPI và Uvicorn
- HTML, CSS, JavaScript

## Kiến trúc dự án

- core/: Lõi thuật toán.
- service/: Lớp dịch vụ.
- web/: Lớp giao diện.
- data/: Dữ liệu tiếng Việt.
- tests/: Kiểm thử.

## Hướng dẫn chạy trên Windows

Tạo môi trường Python:

```powershell
py -3.13 -m venv .venv
```

Cài đặt thư viện:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Khởi chạy website:

```powershell
.\.venv\Scripts\python.exe -m uvicorn service.main:app --host 127.0.0.1 --port 8000 --reload
```

Truy cập: http://127.0.0.1:8000

## Quy trình làm việc nhóm

- Mỗi thành viên làm việc trên nhánh riêng.
- Commit thường xuyên.
- Tạo Pull Request trước khi merge vào main.
- Mỗi Pull Request cần ít nhất một thành viên khác duyệt.

## Tiến độ

Đang khởi tạo kiến trúc và phát triển các chức năng.
Các thuật toán lõi sẽ được tích hợp trong những giai đoạn tiếp theo.