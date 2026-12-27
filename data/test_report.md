# Báo cáo kiểm thử Automata và Telex/VNI

## Đã kiểm thử

- Các âm tiết hợp lệ/bất hợp lệ được tổng hợp trong yêu cầu, gồm các phụ âm đầu `c`, `g`, `ng`, âm cuối `c`, `ch`, `p`, `t`, và các vần như `oă`, `oo`, `uyê`.
- Quy tắc thanh điệu ở âm cuối tắc, nhiều dấu thanh, vị trí đặt dấu và các dạng Unicode NFC.
- Telex `r` là dấu hỏi, `f` là dấu huyền; cách gõ có chữ hoa, dấu câu, xuống dòng và ký tự/số độc lập.
- Toàn bộ bộ test Python: 115 test đạt, 2 test được bỏ qua.

## Giới hạn

- DFA kiểm tra cấu trúc của một âm tiết theo danh sách vần được khai báo; đây không phải bộ từ điển hay bộ kiểm tra chính tả. Từ mượn, tên riêng, cách viết địa phương và các vần hiếm có thể cần được bổ sung theo dữ liệu thực tế.
- `ngũ` được giữ là âm tiết hợp lệ theo tiếng Việt chuẩn.
- Chứng minh Lean mô hình hóa chuyển trạng thái theo các đoạn phụ âm đầu, nguyên âm và phụ âm cuối; chưa chứng minh đầy đủ tính đúng đắn của toàn bộ bảng vần và quy tắc thanh điệu trong Python.
- Chưa xác minh biên dịch Lean trên môi trường hiện tại: các lệnh `lean`/`lake` đều thoát lỗi native và không in thông báo.
