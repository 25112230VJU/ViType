# Báo cáo kiểm thử Automata và Telex/VNI

## Đã kiểm thử

- Các âm tiết hợp lệ/bất hợp lệ được tổng hợp trong yêu cầu, gồm các phụ âm đầu `c`, `g`, `ng`, âm cuối `c`, `ch`, `p`, `t`, và các vần như `oă`, `oo`, `uyê`.
- Quy tắc thanh điệu ở âm cuối tắc, nhiều dấu thanh, vị trí đặt dấu và các dạng Unicode NFC.
- Telex `r` là dấu hỏi, `f` là dấu huyền; cách gõ có chữ hoa, dấu câu, xuống dòng và ký tự/số độc lập.
- Kiểm thử thuộc tính DFA với Hypothesis: âm tiết hợp lệ vẫn được chấp nhận sau khi đổi NFC/NFD, chữ hoa và khoảng trắng; chuỗi có chữ số/ký tự không phải chữ bị từ chối.
- Đo độ phủ câu lệnh và nhánh bằng coverage.py; CI yêu cầu tối thiểu 65% độ phủ tổng.
- Kiểm thử đột biến `core/automata.py` bằng mutmut; CI báo cáo tỷ lệ đột biến bị phát hiện và yêu cầu tối thiểu 80%.
- Lean 4 được biên dịch trong CI sau khi kiểm tra không có `sorry` hoặc `admit`.
- Toàn bộ bộ test Python: 120 test đạt, 2 test được bỏ qua.
- Độ phủ nhánh của `core/automata.py`: 100%; đã bao gồm các nhánh từ chối âm tiết lỗi.

## Giới hạn

- DFA kiểm tra cấu trúc của một âm tiết theo danh sách vần được khai báo; đây không phải bộ từ điển hay bộ kiểm tra chính tả. Từ mượn, tên riêng, cách viết địa phương và các vần hiếm có thể cần được bổ sung theo dữ liệu thực tế.
- `ngũ` được giữ là âm tiết hợp lệ theo tiếng Việt chuẩn.
- Chứng minh Lean mô hình hóa chuyển trạng thái theo các đoạn phụ âm đầu, nguyên âm và phụ âm cuối; chưa chứng minh đầy đủ tính đúng đắn của toàn bộ bảng vần và quy tắc thanh điệu trong Python.
- Lean 4 không chạy được trong môi trường Windows hiện tại; kết quả biên dịch cần được xác nhận từ GitHub Actions.
