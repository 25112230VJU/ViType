"""Tính Levenshtein song song cho từ điển âm tiết cố định đã chuẩn hóa."""
from collections.abc import Iterable


class EditIndex:
    def __init__(self, words: Iterable[str]):
        self.words = list(dict.fromkeys(words))
        self.width = max(map(len, self.words), default=0)
        self.ends = [0] * (self.width + 1)
        self.columns: list[dict[str, int]] = [{} for _ in range(self.width)]
        for i, word in enumerate(self.words):
            bit = 1 << i
            self.ends[len(word)] |= bit
            for column, ch in zip(self.columns, word):
                column[ch] = column.get(ch, 0) | bit

    def search(self, query: str, radius: int) -> list[tuple[int, str]]:
        """Bit t của row[j][d] cho biết D(i,j) <= d đối với từ t có ít nhất j ký tự.

        Khớp ký tự giữ nguyên ngân sách d. Xóa, chèn, thay dùng hàng xóm
        với ngân sách d-1. Chỉ đọc kết quả ở cột đúng độ dài từng từ.
        """
        if radius < 0 or len(query) > self.width + radius:
            return []
        all_words = (1 << len(self.words)) - 1
        width = min(self.width, len(query) + radius)
        zeros = [0] * (radius + 1)
        row = [[all_words if j <= d else 0 for d in range(radius + 1)]
               for j in range(width + 1)]
        for i, ch in enumerate(query, 1):
            prev = row
            row = [zeros] * (width + 1)
            if i <= radius:
                row[0] = [all_words if i <= d else 0 for d in range(radius + 1)]
            for j in range(max(1, i - radius), min(width, i + radius) + 1):
                match = self.columns[j - 1].get(ch, 0)
                diag, up, left = prev[j - 1], prev[j], row[j - 1]
                cell = [diag[0] & match]
                for d in range(1, radius + 1):
                    cell.append((diag[d] & match) | diag[d-1] | up[d-1] | left[d-1])
                row[j] = cell

        found = []
        for j in range(max(0, len(query) - radius), width + 1):
            remaining = self.ends[j]
            for dist, mask in enumerate(row[j]):
                hits = mask & remaining
                remaining ^= hits
                while hits:
                    index = hits.bit_length() - 1
                    found.append((dist, self.words[index]))
                    hits ^= 1 << index
        return found
