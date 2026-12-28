# Dữ liệu ViType

Ngày truy cập và đối chiếu các nguồn công khai là **28/12/2026**. Ngày tải ban đầu của nhóm chưa được ghi nhận. Các số liệu dưới đây mô tả [bản dữ liệu đã kiểm tra](https://github.com/25112230VJU/ViType/tree/2bcd1fef42fa420df1c51b8f312f2fee91645953/data).

## Từ điển tiếng Việt

Tệp [vietnamese_dict_raw.txt](vietnamese_dict_raw.txt) trùng từng byte với [Viet74K.txt](https://github.com/duyet/vietnamese-wordlist/blob/688b0953c8cdb21ee090ce80b83cefdb052fe2cd/Viet74K.txt) trong kho **duyet/vietnamese-wordlist**. [Tài liệu của kho](https://github.com/duyet/vietnamese-wordlist/blob/688b0953c8cdb21ee090ce80b83cefdb052fe2cd/README.md) ghi tên Hồ Ngọc Đức (Ho Ngoc Duc). Hai tệp có cùng mã đối tượng Git `fa6a507700cbc0eebdb8d9e94e05d298138378fb`.

Kho đối chiếu công bố [GNU General Public License phiên bản 2](https://github.com/duyet/vietnamese-wordlist/blob/688b0953c8cdb21ee090ce80b83cefdb052fe2cd/LICENSE). [Bản sao giấy phép](Viet74K-LICENSE.txt) đi kèm danh sách từ. Thông tin này chỉ áp dụng cho nguồn Viet74K được nêu ở đây.

| Bước đối chiếu | Số lượng |
|---|---:|
| Dòng trong tệp từ điển gốc | 73.901 |
| Mục phân biệt sau khi chuyển về chữ thường, chuẩn hóa Unicode NFC và khoảng trắng | 72.515 |
| Mục trong [word_freq.json](word_freq.json) ngoài tập trên | 13 |
| Tổng mục từ và cụm từ trong bản đang dùng | 72.528 |

Cả 72.515 mục đã chuẩn hóa đều có trong dữ liệu đang dùng. 13 mục còn lại gồm các cụm như “xin chào” và “chúc ngủ ngon”. Chưa xác định nguồn riêng của 13 mục này.

[build_dataset.py](../build_dataset.py) đọc cả dữ liệu đã có, cộng trọng số khi nhập từ điển và có thể gộp thêm câu từ kho trò chơi. Chạy lại trên tệp có sẵn có thể làm thay đổi trọng số và số mục. Giá trị mặc định 10 cho dòng không có số đếm là trọng số của chương trình. [Mô hình Bigram](../core/word_suggestion.py) học các cặp từ liền kề trong từng mục của `word_freq.json`. Chưa xác định một kho văn bản độc lập cho mô hình này.

## Ca dao, thành ngữ và tục ngữ

[ca_dao.txt](ca_dao.txt) chứa 282 đoạn phân tách bằng `**`. [build_idioms.py](../build_idioms.py) ghép dòng, chuẩn hóa văn bản và phân nhóm theo độ dài. Bản [idioms_proverbs.json](idioms_proverbs.json) có 94 câu mỗi mức dễ, trung bình và khó. Cả 282 mục đều có trường giải nghĩa chứa nội dung.

Nguồn đối chiếu là [Tổng hợp ca dao, tục ngữ Việt Nam](https://gist.github.com/tuyenld/da9d7c7ed285c3aa6f0853e69b00cb17) do **tuyenld** đăng trên GitHub Gist. Sau khi chuẩn hóa chữ hoa, chữ thường, dấu câu và khoảng trắng, nội dung 281/282 đoạn xuất hiện trong phần danh sách. Ở đoạn còn lại, phần danh sách bị thiếu chữ trong “bán bè”, còn phần chú giải của cùng trang ghi đủ.

Phép đối chiếu trên chỉ xét văn bản câu hỏi. Chưa xác minh được giấy phép mở của bản sưu tập, nguồn gốc và quyền sử dụng của toàn bộ phần giải nghĩa. Không áp dụng giấy phép Viet74K cho các tệp này.

## Mẫu lỗi chính tả và kết quả đo

[spelling_errors.csv](spelling_errors.csv) gồm 2.200 mẫu mô phỏng, chia đều thành 11 nhóm, mỗi nhóm 200 mẫu. [core/error_gen.py](../core/error_gen.py) tạo lỗi từ các âm tiết trong từ điển với hạt giống mặc định 42. Các mẫu này phục vụ đánh giá có kiểm soát.

[run_experiments.py](../run_experiments.py) sử dụng bộ lỗi đã lưu để đo độ chính xác và hiệu năng. Xem [hướng dẫn chạy](../README.md#results) và [số liệu so sánh](validation/comparison.csv).
