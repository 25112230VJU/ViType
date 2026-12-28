# ViType — Khám phá tiếng Việt

**Bài tập lớn Toán rời rạc · Nhóm 3 · Đề tài 34**

ViType giúp người dùng luyện thành ngữ, tục ngữ và kiểm tra chính tả tiếng Việt. Trang **Thống kê** cho phép theo dõi kết quả chơi và so sánh các thuật toán tìm kiếm trên cùng dữ liệu.

[Chạy trên Windows](#chay) · [Dùng thử](#demo) · [Thuật toán](#algorithms) · [Kiểm thử](#tests) · [Thực nghiệm](#results)

<a id="chay"></a>
## 1. Chạy trên Windows

Cần Python 3.13 và Git. Nếu đã có mã nguồn, mở PowerShell tại thư mục chứa `requirements.txt` và bỏ qua bước tải dự án.

```powershell
git clone https://github.com/25112230VJU/ViType.git
Set-Location ViType
```

Tạo môi trường ảo và cài các thư viện chạy web trong lần đầu. Nếu đã có môi trường `.venv` phù hợp, bỏ qua lệnh tạo môi trường.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Khởi động máy chủ từ thư mục gốc của dự án. Các lệnh dùng trực tiếp Python trong môi trường ảo nên không cần kích hoạt bằng PowerShell.

```powershell
.\.venv\Scripts\python.exe -m uvicorn service.main:app --host 127.0.0.1 --port 8000 --reload
```

Sau khi máy chủ báo `Application startup complete`, mở [ViType](http://127.0.0.1:8000/). Giữ cửa sổ PowerShell mở khi sử dụng. Nhấn **Ctrl+C** để dừng máy chủ.

- [Kiểm tra máy chủ](http://127.0.0.1:8000/api/health) trả về trường `status` có giá trị `ok`.
- [Tài liệu API](http://127.0.0.1:8000/docs) cho phép thử trực tiếp các yêu cầu FastAPI.

<a id="demo"></a>
## 2. Dùng thử các chức năng

| Chức năng | Cách thử |
|---|---|
| Đoán ngôn từ | Chọn độ khó, đọc gợi ý về ý nghĩa rồi nhập đầy đủ thành ngữ hoặc tục ngữ. |
| Điền từ còn thiếu | Nhập các từ bị ẩn theo thứ tự từ trái sang phải, cách nhau bằng dấu cách. |
| Soạn thảo tự do | Gõ `học` để xem gợi ý theo tiền tố. Thêm dấu cách sau `học` để dự đoán từ tiếp theo. |
| Kết quả của bạn | Hoàn thành một lượt chơi rồi lọc lịch sử theo chế độ để xem điểm, độ chính xác và tổng thời gian. |
| Hiệu năng thuật toán | So sánh Trie với Radix Tree, đổi ngưỡng tìm kiếm của BK-Tree và sắp xếp độ chính xác theo loại lỗi. |

Mỗi lượt chơi có 10 câu và 3 lượt gợi ý. Thời gian cho mỗi câu ở mức Dễ, Trung bình và Khó lần lượt là 60, 50 và 45 giây. Dùng gợi ý làm giảm một nửa phần thưởng tốc độ của câu đó.

### Thử chuyển kiểu gõ và kiểm tra chính tả

Dán văn bản vào trình soạn thảo, chọn kiểu gõ rồi bấm **Chuyển kiểu gõ**.

| Kiểu gõ | Đầu vào | Kết quả mong đợi |
|---|---|---|
| Telex | `Tooi ddang hocj tieengs Vieetj.` | Tôi đang học tiếng Việt. |
| VNI | `To6i d9ang hoc5 tie6ng1 Vie6t5.` | Tôi đang học tiếng Việt. |

Để thử **Kiểm tra chính tả**, dán `Tooi hiêur.` rồi bấm nút kiểm tra ngay. Chọn **Thay thế** hoặc **Bỏ qua** cho từng gợi ý. Dùng **Hoàn tác** để khôi phục nội dung trước khi thay thế.

<a id="algorithms"></a>
## 3. Cấu trúc dữ liệu và thuật toán

| Thành phần | Cách áp dụng trong ViType |
|---|---|
| [Trie và Radix Tree](core/word_suggestion.py) | Trie lưu sẵn các gợi ý ưu tiên tại nút. Radix Tree nén đường đi thành cạnh chứa chuỗi, sau đó thu thập và sắp xếp các từ khớp tiền tố. |
| [Bigram](core/word_suggestion.py) | Đếm các cặp từ kề nhau trong dữ liệu và xếp hạng từ có thể xuất hiện sau từ vừa nhập. |
| [Levenshtein](core/levenshtein.py) | Dùng quy hoạch động để tìm số phép chèn, xóa và thay thế ký tự tối thiểu giữa hai chuỗi. |
| [BK-Tree](core/bktree.py) | Dùng khoảng cách Levenshtein và bất đẳng thức tam giác để loại những nhánh không thể chứa đáp án. |
| [DFA](core/automata.py) và [Lean 4](core/syllable_proofs.lean) | DFA kiểm tra cấu trúc âm tiết theo các quy tắc đã khai báo. Định lý `syllable_correct` đối chiếu DFA với mẫu `onset? vowel+ coda?` cho mọi chuỗi phân đoạn. Phạm vi này chưa bao gồm bảng vần, dấu thanh và xử lý ngoại lệ trong Python. |
| [Telex/VNI](core/vietnamese_ime.py) và [gợi ý sửa lỗi](core/suggest.py) | Chuẩn hóa Unicode, giải mã chuỗi phím và kết hợp ứng viên hợp lệ với kết quả tìm gần đúng. |
| [Tập hợp, bộ đếm và Fisher–Yates](service/main.py) | Lọc câu trùng, loại gợi ý nghĩa trùng trong chế độ Đoán ngôn từ và xáo trộn một phần để chọn 10 câu. |
| [Ngăn xếp](web/static/editor.js) | Hoàn tác theo nguyên tắc vào sau, ra trước (LIFO), lưu tối đa 50 trạng thái. |

### Chi phí tính toán

- Với tiền tố dài `p` và tối đa `k` gợi ý đã lưu sẵn, Trie truy vấn trong thời gian trung bình `O(p + k)` khi tra cạnh bằng bảng băm.
- Với hai chuỗi dài `m` và `n`, Levenshtein dùng bảng đầy đủ tốn `O(mn)` thời gian và bộ nhớ. Phiên bản hai hàng giảm bộ nhớ phụ xuống `O(min(m, n))`.
- Tại một nút BK-Tree cách truy vấn một khoảng `d`, nhánh có nhãn `k` chỉ cần xét khi `|d − k| ≤ t`, với `t` là ngưỡng sai cho phép. Khi `t` tăng, cây có thể phải duyệt gần như toàn bộ từ điển.
- Thống kê người chơi duyệt một lần qua `n` lượt được chọn để tính các chỉ số tổng hợp, mất `O(n)` thời gian. Độ chính xác bằng tổng số câu đúng chia cho tổng số câu, kể cả câu hết giờ.

## 4. Kiến trúc và công nghệ

Trình duyệt chạy HTML, CSS và JavaScript. Giao diện gửi yêu cầu đến FastAPI qua HTTP. Máy chủ Uvicorn chạy ứng dụng Python và trả kết quả cho giao diện.

| Thư mục | Nội dung |
|---|---|
| [core/](core/) | Thuật toán, xử lý tiếng Việt, sinh lỗi và đánh giá |
| [service/](service/) | API trò chơi, trình soạn thảo và thống kê |
| [web/](web/) | Giao diện, hình ảnh, biểu đồ và lịch sử chơi |
| [data/](data/) | Từ điển, câu hỏi, mẫu lỗi và kết quả thực nghiệm. Xem [nguồn dữ liệu và giấy phép](data/README.md). |
| [tests/](tests/) | Kiểm thử tự động bằng pytest |

<a id="tests"></a>
## 5. Kiểm thử

Sau khi cài các thư viện trong `requirements.txt`, mở PowerShell tại thư mục gốc. Cài thêm pytest để chạy kiểm thử, Hypothesis để sinh dữ liệu kiểm thử theo thuộc tính và Matplotlib để kiểm tra phần biểu đồ.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-experiments.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pytest -q -rs
```

Bản trước tối ưu có [194 kiểm thử Python và mutation score DFA 84,2%](https://github.com/25112230VJU/ViType/actions/runs/52235572083) cùng [14 kiểm thử Chromium](https://github.com/25112230VJU/ViType/actions/runs/52235572038). Bản tối ưu bổ sung hai kiểm thử đối chứng trong [test_parallel_edit.py](tests/test_parallel_edit.py). Lần chạy cục bộ trên Linux đạt 196/196 bài Python và độ phủ nhánh riêng của `core/` đạt 432/470 (91,91%). Chạy riêng bộ giao diện theo [hướng dẫn Playwright](e2e/browser.py).

Tùy chọn `-rs` hiển thị lý do bỏ qua kiểm thử, chẳng hạn khi thiếu Matplotlib. Bộ kiểm thử Python không bao quát mọi thao tác giao diện.

<a id="results"></a>
## 6. Kết quả thực nghiệm

### Độ chính xác gợi ý

Bộ [mẫu lỗi](data/spelling_errors.csv) gồm 2.200 mẫu mô phỏng thuộc 11 nhóm, mỗi nhóm 200 mẫu. Trong [kết quả đánh giá](data/eval_accuracy.csv), đáp án đúng đứng đầu ở **29,2%** số mẫu và nằm trong ba gợi ý đầu ở **42,3%** số mẫu. Chênh lệch là 13,1 điểm phần trăm.

Bộ sinh lỗi loại những trường hợp chuỗi sai vẫn là một âm tiết có trong từ điển. Vì vậy, hai tỷ lệ trên chưa đánh giá được khả năng phân biệt các từ hợp lệ trong những ngữ cảnh khác nhau.

### So sánh cấu trúc tìm kiếm

Trên 72.528 mục từ và cụm từ, Trie có 297.042 nút và Radix Tree có 94.947 nút. Radix Tree giảm khoảng 68,04% số nút. Số nút chưa phản ánh trực tiếp dung lượng bộ nhớ. Trang thống kê đo thời gian truy vấn 8 tiền tố, mỗi tiền tố lấy tối đa 5 gợi ý, rồi hiển thị trung vị của 31 lượt đo sau khi khởi động thử.

Bảng dưới lấy từ [eval_benchmark.csv](data/eval_benchmark.csv) với 11.057 âm tiết và 300 truy vấn. Thời gian là **trung bình theo truy vấn**. Hệ số tăng tốc bằng thời gian vét cạn chia cho thời gian BK-Tree.

| Ngưỡng | BK-Tree (ms) | Vét cạn (ms) | Tăng tốc | Tỷ lệ nút đã duyệt |
|---:|---:|---:|---:|---:|
| 1 | 4,3451 | 55,0136 | 12,66 lần | 7,3% |
| 2 | 23,5024 | 61,4586 | 2,61 lần | 35,3% |
| 3 | 53,6588 | 66,7225 | 1,24 lần | 70,1% |

Ở ngưỡng 3, BK-Tree duyệt hơn 70% số nút nên lợi thế về tốc độ thu hẹp đáng kể so với ngưỡng 1.

### Tối ưu truy vấn sửa lỗi

[cProfile](data/validation/profile.txt) ghi nhận 210.458 lần gọi `levenshtein_fast` trong 100 truy vấn trước tối ưu. Chi phí chính đến từ việc tính lại khoảng cách ở từng nút BK-Tree. Thời gian đo bên dưới không bao gồm profiler, khởi tạo từ điển, mạng hay giao diện.

[Chỉ mục song song](core/parallel_edit.py) dành một bit cho mỗi âm tiết. Ở ô (i, j) và ngân sách d, bit bật nếu hai tiền tố có khoảng cách không quá d. Ký tự khớp giữ nguyên d. Các phép chèn, xóa, thay dùng d−1. Đọc mức d nhỏ nhất ở cột kết thúc của từ để lấy khoảng cách chính xác. Cách này dùng thêm bộ nhớ cho các mặt nạ ký tự và xử lý nhiều âm tiết trong một phép toán bit. BK-Tree vẫn dùng để đối chứng, đo các ngưỡng và dự phòng ngoài phạm vi chỉ mục. Việc giải mã Telex/VNI và xếp hạng giữ nguyên.

[Phép đo](data/validation/comparison.csv) trên Linux x86_64, AMD EPYC 9V74, Python 3.12.16, seed 0. Mỗi truy vấn lấy trung vị 3 vòng rồi tính phân bố trên 100 truy vấn. Với gợi ý tiền tố, đo riêng 8 tiền tố, mỗi tiền tố 31 vòng sau khởi động. Xem [cấu hình và mẫu](data/validation/machine.json).

| Hàm | Trung vị (ms) | IQR (ms) | P95 (ms) | Số mẫu ≥ 20 ms |
|---|---:|---:|---:|---:|
| Sửa lỗi với BK-Tree | 14,2699 | 15,7128 | 26,7449 | 31/100 |
| Sửa lỗi với chỉ mục song song | 0,1259 | 0,1561 | 0,5294 | 0/100 |
| Gợi ý tiền tố trên ứng dụng | 0,0029 | 0,0007 | 0,0039 | 0/8 |
| Trie trực tiếp | 0,0011 | 0,0002 | 0,0014 | 0/8 |
| Radix dùng đối chứng | 0,6066 | 7,3713 | 24,5112 | 1/8 |

Đối chiếu riêng trên 2.200 mẫu cho cùng danh sách và thứ tự gợi ý trước và sau tối ưu. Kết quả thời gian chỉ áp dụng cho cấu hình đã đo. Các CSV ở thư mục gốc `data/` lưu phép đo cũ.

### Tái lập phép đo

Sau khi cài các phụ thuộc ở mục 1 và 5, chạy từ thư mục dự án trên PowerShell.

```powershell
.\.venv\Scripts\python.exe -X utf8 run_experiments.py
```

[run_experiments.py](run_experiments.py) in đường dẫn thư mục kết quả mới. Tập lệnh so sánh hai cách sửa lỗi, kiểm tra trùng khớp trên 100 truy vấn, ghi hồ sơ cProfile, đo tiền tố, chạy `core.evaluate` và `core.perf_stats` trong bản sao tạm, xuất CSV và biểu đồ. Từ điển cùng bộ lỗi có sẵn được dùng cố định. Thêm `--quick` để chỉ đo trước/sau và các cây tiền tố, hoặc `--output .\ket-qua-01` để chọn thư mục mới. Nếu đường dẫn đã tồn tại, lệnh dừng để bảo toàn dữ liệu.

## 7. Phân công chính

| Thành viên | Phụ trách |
|---|---|
| Phương | Dữ liệu tiếng Việt, Trie, Radix Tree và Bigram |
| Trang | Levenshtein, BK-Tree, sửa lỗi chính tả và đánh giá hiệu năng |
| Ly | DFA, Telex/VNI, chuẩn hóa Unicode, Lean 4 và kiểm thử |
| Linh | Giao diện web, trò chơi, lớp dịch vụ, tích hợp thuật toán và thống kê |

## 8. Giới hạn và hướng phát triển

- Bộ kiểm tra chủ yếu xử lý từng âm tiết. Tên riêng, từ nước ngoài và lỗi dùng nhầm từ có nghĩa cần thêm dữ liệu ngữ cảnh.
- Từ mới học được cập nhật trong bộ gợi ý của tiến trình máy chủ hiện tại. Khởi động lại máy chủ sẽ mất các mục học thêm. Bộ kiểm tra chính tả dùng từ điển riêng nên vẫn có thể đánh dấu những mục này.
- [Lịch sử chơi](web/static/game-history.js) lưu tối đa 100 lượt gần nhất trong `localStorage` của trình duyệt. Cần dùng cùng trình duyệt, địa chỉ và cổng để xem lại lịch sử.
- Hướng phát triển gồm đồng bộ từ điển học thêm và mở rộng kiểm thử với câu thực tế có cả trường hợp đúng lẫn sai.

## 9. Quy trình đóng góp

Mỗi thành viên làm việc trên nhánh riêng, commit theo từng thay đổi và tạo Pull Request vào `main`. Nhóm yêu cầu ít nhất một thành viên khác duyệt trước khi merge.
