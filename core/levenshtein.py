"""Khoảng cách Levenshtein giữa hai chuỗi (thuật toán Wagner–Fischer).

Khoảng cách Levenshtein = số thao tác ít nhất để biến chuỗi a thành chuỗi b.
Có 3 thao tác, mỗi thao tác tốn 1:
    - chèn   một ký tự
    - xóa    một ký tự
    - thay   một ký tự bằng ký tự khác

Ý tưởng: dp[i][j] = khoảng cách giữa i ký tự ĐẦU của a và j ký tự ĐẦU của b.
    dp[i][0] = i      (xóa hết i ký tự để về chuỗi rỗng)
    dp[0][j] = j      (chèn j ký tự vào chuỗi rỗng)
    dp[i][j] = dp[i-1][j-1]                       nếu a[i-1] == b[j-1]
             = 1 + min(dp[i-1][j],                (xóa)
                       dp[i][j-1],                (chèn)
                       dp[i-1][j-1])              (thay)   nếu khác nhau
Đáp án nằm ở góc dưới phải: dp[len(a)][len(b)].
"""
import unicodedata


def normalize(text: str) -> str:
    """Chuẩn hóa Unicode về NFC.

    Tiếng Việt có thể viết "ệ" bằng 1 ký tự dựng sẵn (NFC) hoặc bằng
    "e" + các dấu rời (NFD). Nếu không chuẩn hóa, hai cách viết này
    bị tính là khác nhau.
    """
    return unicodedata.normalize("NFC", text)


# ---------------------------------------------------------------------------
# 1. Bản dễ hiểu: dựng cả bảng dp
# ---------------------------------------------------------------------------
def build_table(a: str, b: str) -> list[list[int]]:
    """Dựng bảng quy hoạch động (len(a)+1) hàng x (len(b)+1) cột."""
    a, b = normalize(a), normalize(b)
    m, n = len(a), len(b)

    # Bước 1: tạo bảng toàn số 0
    dp = [[0] * (n + 1) for _ in range(m + 1)]

    # Bước 2: điền hàng đầu và cột đầu (trường hợp một chuỗi rỗng)
    for i in range(m + 1):
        dp[i][0] = i
    for j in range(n + 1):
        dp[0][j] = j

    # Bước 3: điền các ô còn lại, từ trên xuống, trái sang phải
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1]          # giống nhau: không tốn gì
            else:
                dp[i][j] = 1 + min(
                    dp[i - 1][j],        # xóa a[i-1]
                    dp[i][j - 1],        # chèn b[j-1]
                    dp[i - 1][j - 1],    # thay a[i-1] bằng b[j-1]
                )
    return dp


def levenshtein(a: str, b: str) -> int:
    """Khoảng cách Levenshtein giữa a và b (đọc từ ô cuối của bảng)."""
    dp = build_table(a, b)
    return dp[-1][-1]


def print_table(a: str, b: str) -> None:
    """In bảng dp ra màn hình, tiện minh họa trong báo cáo và video."""
    a, b = normalize(a), normalize(b)
    dp = build_table(a, b)
    print("      " + "  ".join(["ε"] + list(b)))
    for i, row in enumerate(dp):
        label = "ε" if i == 0 else a[i - 1]
        print(f"{label:>3}   " + "  ".join(str(x) for x in row))


# ---------------------------------------------------------------------------
# 2. Truy vết: tìm chuỗi thao tác cụ thể
# ---------------------------------------------------------------------------
def edit_operations(a: str, b: str) -> list[tuple]:
    """Trả về danh sách thao tác biến a thành b, theo thứ tự từ trái sang phải.

    Mỗi phần tử là một trong:
        ("giữ", x)        giữ nguyên ký tự x
        ("thay", x, y)    thay x bằng y
        ("xóa", x)        xóa ký tự x
        ("chèn", y)       chèn ký tự y
    Dùng để giải thích cho người chơi "bạn sai ở đâu".
    """
    a, b = normalize(a), normalize(b)
    dp = build_table(a, b)

    ops = []
    i, j = len(a), len(b)
    # Đi ngược từ góc dưới phải về góc trên trái
    while i > 0 or j > 0:
        if i > 0 and j > 0 and a[i - 1] == b[j - 1] and dp[i][j] == dp[i - 1][j - 1]:
            ops.append(("giữ", a[i - 1]))
            i, j = i - 1, j - 1
        elif i > 0 and j > 0 and dp[i][j] == dp[i - 1][j - 1] + 1:
            ops.append(("thay", a[i - 1], b[j - 1]))
            i, j = i - 1, j - 1
        elif i > 0 and dp[i][j] == dp[i - 1][j] + 1:
            ops.append(("xóa", a[i - 1]))
            i -= 1
        else:
            ops.append(("chèn", b[j - 1]))
            j -= 1
    ops.reverse()
    return ops


# ---------------------------------------------------------------------------
# 3. Bản nhanh: chỉ giữ 2 hàng (dùng cho BK-Tree)
# ---------------------------------------------------------------------------
def levenshtein_fast(a: str, b: str) -> int:
    """Cùng kết quả với levenshtein nhưng chỉ tốn O(min(m, n)) bộ nhớ.

    Để tính hàng i ta chỉ cần hàng i-1, nên không cần lưu cả bảng.
    """
    a, b = normalize(a), normalize(b)
    if len(a) < len(b):
        a, b = b, a                      # cho b là chuỗi ngắn hơn
    if not b:
        return len(a)

    prev = list(range(len(b) + 1))       # hàng 0
    for i, ca in enumerate(a, start=1):
        cur = [i]                        # ô đầu hàng: dp[i][0] = i
        for j, cb in enumerate(b, start=1):
            if ca == cb:
                cur.append(prev[j - 1])
            else:
                cur.append(1 + min(prev[j], cur[j - 1], prev[j - 1]))
        prev = cur
    return prev[-1]


# ---------------------------------------------------------------------------
# 4. Bản có ngưỡng: dừng sớm khi chắc chắn đã quá xa
# ---------------------------------------------------------------------------
def levenshtein_bounded(a: str, b: str, max_dist: int) -> int:
    """Như levenshtein_fast nhưng dừng sớm.

    Nếu khoảng cách thật <= max_dist thì trả về đúng giá trị đó,
    ngược lại trả về max_dist + 1 (nghĩa là "xa quá, bỏ qua").
    Hai mẹo cắt bớt việc:
      - hai chuỗi lệch độ dài hơn max_dist thì chắc chắn xa hơn max_dist;
      - giá trị nhỏ nhất của một hàng không bao giờ giảm khi đi xuống,
        nên nếu cả hàng đều > max_dist thì dừng luôn.
    """
    a, b = normalize(a), normalize(b)
    if abs(len(a) - len(b)) > max_dist:
        return max_dist + 1
    if len(a) < len(b):
        a, b = b, a
    if not b:
        return len(a) if len(a) <= max_dist else max_dist + 1

    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, start=1):
        cur = [i]
        for j, cb in enumerate(b, start=1):
            if ca == cb:
                cur.append(prev[j - 1])
            else:
                cur.append(1 + min(prev[j], cur[j - 1], prev[j - 1]))
        if min(cur) > max_dist:
            return max_dist + 1
        prev = cur
    return prev[-1] if prev[-1] <= max_dist else max_dist + 1