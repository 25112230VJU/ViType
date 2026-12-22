"""BK-Tree (Burkhard–Keller tree) để tìm các từ gần giống nhau.

Cấu trúc (giống mô tả trong bài GeeksforGeeks "BK Tree – Introduction & Implementation"):
    - Mỗi nút lưu một từ.
    - Nút con của một nút được gắn với một số nguyên k, là khoảng cách
      chỉnh sửa (Levenshtein) giữa từ của nút con và từ của nút cha.
    - Mỗi nút có tối đa một con cho mỗi giá trị k.

Thêm từ mới (add):
    1. Tính d = khoảng cách giữa từ mới và từ ở nút hiện tại.
    2. d == 0: từ đã có, bỏ qua.
    3. Chưa có con nhãn d: gắn từ mới làm con nhãn d.
    4. Đã có con nhãn d: đi xuống con đó và lặp lại.

Tìm các từ gần với query trong ngưỡng TOL (get_similar_words):
    1. Tính d = khoảng cách giữa query và từ ở nút hiện tại.
    2. d <= TOL: đưa từ này vào kết quả.
    3. Chỉ đi xuống các con có nhãn k thỏa  d - TOL <= k <= d + TOL.
       Lý do (bất đẳng thức tam giác): mọi từ trong nhánh con nhãn k
       cách query ít nhất |d - k|, nên nếu |d - k| > TOL thì cả nhánh
       đó không thể có đáp án và được bỏ qua.

Khác bài báo: dùng dict thay mảng cố định (không giới hạn độ dài từ hay
số nút) và không dùng biến toàn cục.
"""
from typing import Callable, Iterable

from core.levenshtein import levenshtein_fast, normalize


class Node:
    """Một nút của BK-Tree."""

    def __init__(self, word: str):
        self.word = word
        self.children: dict[int, "Node"] = {}      # nhãn k -> nút con


class BKTree:
    def __init__(self, distance: Callable[[str, str], int] = levenshtein_fast):
        self.distance = distance
        self.root: Node | None = None
        self.size = 0
        self.last_visited = 0     # số nút đã tính khoảng cách ở lần tìm gần nhất

    def __len__(self) -> int:
        return self.size

    # ------------------------------------------------------------------
    # Thêm từ
    # ------------------------------------------------------------------
    def add(self, word: str) -> bool:
        """Thêm một từ vào cây. Trả về False nếu từ đã có."""
        word = normalize(word)
        if self.root is None:
            self.root = Node(word)
            self.size = 1
            return True
        return self._add(self.root, word)

    def _add(self, node: Node, word: str) -> bool:
        d = self.distance(word, node.word)
        if d == 0:
            return False                           # từ đã tồn tại
        if d not in node.children:
            node.children[d] = Node(word)          # nhánh trống: gắn vào đây
            self.size += 1
            return True
        return self._add(node.children[d], word)   # nhánh đã có: đi xuống tiếp

    def extend(self, words: Iterable[str]) -> None:
        """Thêm nhiều từ."""
        for w in words:
            self.add(w)

    # ------------------------------------------------------------------
    # Tìm từ gần giống
    # ------------------------------------------------------------------
    def get_similar_words(self, query: str, tol: int) -> list[tuple[int, str]]:
        """Trả về [(khoảng_cách, từ)] của mọi từ cách query không quá tol.

        Kết quả sắp theo khoảng cách tăng dần, rồi theo chữ cái.
        """
        self.last_visited = 0
        results: list[tuple[int, str]] = []
        if self.root is not None:
            self._collect(self.root, normalize(query), tol, results)
        results.sort()
        return results

    def _collect(self, node: Node, query: str, tol: int,
                 results: list[tuple[int, str]]) -> None:
        d = self.distance(query, node.word)
        self.last_visited += 1
        if d <= tol:
            results.append((d, node.word))
        for k, child in node.children.items():
            if d - tol <= k <= d + tol:            # quy tắc cắt tỉa
                self._collect(child, query, tol, results)

    # tên ngắn gọn dùng ở các phần khác của dự án
    search = get_similar_words


def brute_force_search(words: Iterable[str], query: str, tol: int,
                       distance: Callable[[str, str], int] = levenshtein_fast
                       ) -> list[tuple[int, str]]:
    """Tìm vét cạn: so query với mọi từ. Dùng để kiểm tra BK-Tree."""
    query = normalize(query)
    results = []
    for w in set(normalize(x) for x in words):
        d = distance(query, w)
        if d <= tol:
            results.append((d, w))
    results.sort()
    return results