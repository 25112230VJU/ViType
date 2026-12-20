"""Khoảng cách Levenshtein (chỉnh sửa) giữa hai chuỗi tiếng Việt.

Ba thao tác, mỗi thao tác tốn 1: chèn, xóa, thay thế một ký tự.
Chuỗi luôn được chuẩn hóa Unicode NFC trước khi so sánh, để "ệ" dựng sẵn
và "e" + dấu rời được coi là cùng một ký tự.
"""
import unicodedata


def normalize(text: str) -> str:
    """Chuẩn hóa Unicode về dạng NFC."""
    return unicodedata.normalize("NFC", text)


def levenshtein(a: str, b: str) -> int:
    """Trả về khoảng cách Levenshtein giữa a và b.

    Dùng quy hoạch động, chỉ giữ 2 hàng: thời gian O(m*n), bộ nhớ O(min(m, n)).
    """
    a, b = normalize(a), normalize(b)
    if a == b:
        return 0
    if len(a) < len(b):
        a, b = b, a  # b là chuỗi ngắn hơn
    if not b:
        return len(a)

    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, start=1):
        cur = [i]
        for j, cb in enumerate(b, start=1):
            cost = 0 if ca == cb else 1
            cur.append(min(
                prev[j] + 1,         # xóa ca
                cur[j - 1] + 1,      # chèn cb
                prev[j - 1] + cost,  # thay thế (hoặc giữ nguyên)
            ))
        prev = cur
    return prev[-1]


def levenshtein_bounded(a: str, b: str, max_dist: int) -> int:
    """Như levenshtein nhưng dừng sớm khi khoảng cách chắc chắn > max_dist.

    Nếu khoảng cách thật <= max_dist thì trả về đúng giá trị đó,
    ngược lại trả về max_dist + 1. Dùng khi chỉ cần biết "có gần không".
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
            cost = 0 if ca == cb else 1
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + cost))
        if min(cur) > max_dist:  # mọi đường đi đều đã vượt ngưỡng
            return max_dist + 1
        prev = cur
    return prev[-1] if prev[-1] <= max_dist else max_dist + 1