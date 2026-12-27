"""Bàn phím QWERTY: các phím kề nhau. Dùng để sinh lỗi gõ nhầm phím,
và (sau này) để tính trọng số thay thế trong Damerau–Levenshtein."""
import unicodedata

ROWS = [("qwertyuiop", 0.0), ("asdfghjkl", 0.25), ("zxcvbnm", 0.75)]  # (hàng phím, độ lệch)


def _build_neighbors() -> dict[str, list[str]]:
    pos = {}
    for r, (keys, offset) in enumerate(ROWS):
        for c, ch in enumerate(keys):
            pos[ch] = (r, c + offset)
    neighbors = {}
    for ch, (r, x) in pos.items():
        near = []
        for ch2, (r2, x2) in pos.items():
            if ch2 == ch:
                continue
            dx = abs(x - x2)
            if (r == r2 and dx == 1.0) or (abs(r - r2) == 1 and dx < 1.0):
                near.append(ch2)
        neighbors[ch] = sorted(near)
    return neighbors


KEY_NEIGHBORS: dict[str, list[str]] = _build_neighbors()


def base_letter(ch: str) -> str:
    """Chữ cái gốc bỏ dấu: 'ệ' -> 'e', 'đ' -> 'd'."""
    if ch in "đĐ":
        return "d"
    d = unicodedata.normalize("NFD", ch)
    return d[0].lower() if d else ch.lower()


def are_adjacent(a: str, b: str) -> bool:
    """Hai ký tự (có thể có dấu) có nằm trên hai phím kề nhau không."""
    return base_letter(b) in KEY_NEIGHBORS.get(base_letter(a), [])