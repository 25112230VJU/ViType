import json
import random
import time
import unicodedata
from collections import defaultdict
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
WORD_FREQ_PATH = DATA_DIR / "word_freq.json"
IDIOMS_PATH = DATA_DIR / "idioms_proverbs.json"


def normalize_text(text: str) -> str:
    """Chuẩn hóa chuỗi: viết thường, bỏ khoảng trắng thừa, Unicode NFC."""
    return unicodedata.normalize("NFC", " ".join(text.strip().lower().split()))


def remove_accents(text: str) -> str:
    """Bỏ dấu tiếng Việt và chuyển đ -> d."""
    text = normalize_text(text)
    text = text.replace("đ", "d")
    nfd = unicodedata.normalize("NFD", text)
    return "".join(ch for ch in nfd if unicodedata.category(ch) != "Mn")


# ==========================================
# 1. TRIE LƯU TOP-K (Có dấu & Không dấu)
# ==========================================
class TrieNode:
    def __init__(self):
        self.children: dict[str, TrieNode] = {}
        self.is_end: bool = False
        self.freq: int = 0
        self.top_k: list[tuple[int, str]] = []


class Trie:
    def __init__(self, k: int = 5):
        self.root = TrieNode()
        self.k = k
        self.node_count = 1

    def _update_top_k(self, node: TrieNode, word: str, freq: int):
        node.top_k = [(f, w) for f, w in node.top_k if w != word]
        node.top_k.append((freq, word))
        node.top_k.sort(key=lambda x: (-x[0], len(x[1]), x[1]))
        node.top_k = node.top_k[: self.k]

    def insert(self, word: str, freq: int = 1, key: str | None = None):
        word = normalize_text(word)
        path = normalize_text(key) if key is not None else word
        if not word or not path:
            return
        node = self.root
        self._update_top_k(node, word, freq)
        for ch in path:
            if ch not in node.children:
                node.children[ch] = TrieNode()
                self.node_count += 1
            node = node.children[ch]
            self._update_top_k(node, word, freq)
        node.is_end = True
        node.freq = freq

    def suggest(self, prefix: str, top_k: int | None = None) -> list[str]:
        prefix = normalize_text(prefix)
        if not prefix:
            return []
        node = self.root
        for ch in prefix:
            if ch not in node.children:
                return []
            node = node.children[ch]
        limit = top_k if top_k is not None else self.k
        return [w for _, w in node.top_k[:limit]]


# ==========================================
# 2. RADIX TREE (Đối chứng trên Dashboard)
# ==========================================
class RadixNode:
    def __init__(self):
        self.children: dict[str, RadixNode] = {}
        self.is_end: bool = False
        self.freq: int = 0
        self.word: str = ""


class RadixTree:
    def __init__(self):
        self.root = RadixNode()
        self.node_count = 1

    def _common_prefix_len(self, a: str, b: str) -> int:
        i = 0
        while i < len(a) and i < len(b) and a[i] == b[i]:
            i += 1
        return i

    def insert(self, word: str, freq: int = 1):
        word = normalize_text(word)
        if not word:
            return
        node = self.root
        rem = word
        while rem:
            matched = False
            for edge, child in list(node.children.items()):
                cpl = self._common_prefix_len(rem, edge)
                if cpl > 0:
                    matched = True
                    if cpl == len(edge):
                        node = child
                        rem = rem[cpl:]
                    else:
                        split_node = RadixNode()
                        self.node_count += 1
                        common = edge[:cpl]
                        old_suffix = edge[cpl:]
                        new_suffix = rem[cpl:]

                        del node.children[edge]
                        node.children[common] = split_node
                        split_node.children[old_suffix] = child

                        if new_suffix:
                            new_leaf = RadixNode()
                            new_leaf.is_end = True
                            new_leaf.freq = freq
                            new_leaf.word = word
                            split_node.children[new_suffix] = new_leaf
                            self.node_count += 1
                        else:
                            split_node.is_end = True
                            split_node.freq = freq
                            split_node.word = word
                        return
                    break
            if not matched:
                leaf = RadixNode()
                leaf.is_end = True
                leaf.freq = freq
                leaf.word = word
                node.children[rem] = leaf
                self.node_count += 1
                return
        node.is_end = True
        node.freq = freq
        node.word = word

    def _collect(self, node: RadixNode, results: list[tuple[int, str]]):
        if node.is_end:
            results.append((node.freq, node.word))
        for child in node.children.values():
            self._collect(child, results)

    def suggest(self, prefix: str, top_k: int = 5) -> list[str]:
        prefix = normalize_text(prefix)
        if not prefix:
            return []
        node = self.root
        rem = prefix
        while rem:
            found = False
            for edge, child in node.children.items():
                cpl = self._common_prefix_len(rem, edge)
                if cpl == len(edge):
                    node = child
                    rem = rem[cpl:]
                    found = True
                    break
                if cpl == len(rem):
                    node = child
                    rem = ""
                    found = True
                    break
            if not found:
                return []
        results: list[tuple[int, str]] = []
        self._collect(node, results)
        results.sort(key=lambda x: (-x[0], len(x[1]), x[1]))
        return [w for _, w in results[:top_k]]


# ==========================================
# 3. BIGRAM & HỌC TỪ MỚI (Grammarly)
# ==========================================
class BigramModel:
    def __init__(self):
        self.counts: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))

    def train_sentence(self, sentence: str):
        tokens = normalize_text(sentence).split()
        for i in range(len(tokens) - 1):
            self.counts[tokens[i]][tokens[i + 1]] += 1

    def predict_next(self, prev_word: str, top_k: int = 5) -> list[str]:
        w = normalize_text(prev_word)
        if w not in self.counts:
            return []
        items = sorted(self.counts[w].items(), key=lambda x: (-x[1], x[0]))
        return [word for word, _ in items[:top_k]]


# ==========================================
# 4. ENGINE CHÍNH
# ==========================================
class ViTypeSuggestionEngine:
    def __init__(self):
        self.word_freq: dict[str, int] = {}
        self.trie = Trie(k=5)
        self.unaccented_trie = Trie(k=5)
        self.radix = RadixTree()
        self.bigram = BigramModel()
        self.idioms: list[dict] = []
        self.load_all()

    def load_all(self):
        if WORD_FREQ_PATH.exists():
            with WORD_FREQ_PATH.open("r", encoding="utf-8") as f:
                self.word_freq = json.load(f)
            for phrase, freq in self.word_freq.items():
                self.trie.insert(phrase, freq)
                self.unaccented_trie.insert(phrase, freq, key=remove_accents(phrase))
                self.radix.insert(phrase, freq)
                self.bigram.train_sentence(phrase)

        if not IDIOMS_PATH.exists():
            try:
                from build_idioms import build_idioms
                build_idioms()
            except Exception as e:
                print(f"[CẢNH BÁO] Không thể tự tạo {IDIOMS_PATH.name}: {e}")

        if IDIOMS_PATH.exists():
            with IDIOMS_PATH.open("r", encoding="utf-8") as f:
                self.idioms = json.load(f)
                
    def suggest_words(self, prefix: str, top_k: int = 5) -> list[str]:
        """Gợi ý từ theo tiền tố (hỗ trợ cả có dấu và không dấu, đổi đ -> d)."""
        clean = normalize_text(prefix)
        if not clean:
            return []
        unaccented = remove_accents(clean)
        if clean == unaccented:
            return self.unaccented_trie.suggest(unaccented, top_k=top_k)
        return self.trie.suggest(clean, top_k=top_k)

    def predict_next_word(self, last_word: str, top_k: int = 5) -> list[str]:
        """Đoán từ tiếp theo dựa trên Bigram."""
        return self.bigram.predict_next(last_word, top_k=top_k)

    def learn_new_word(self, phrase: str):
        """Học từ mới người dùng vừa gõ và cập nhật vào Trie, Radix, Bigram."""
        clean = normalize_text(phrase)
        if not clean:
            return
        new_freq = self.word_freq.get(clean, 0) + 1
        self.word_freq[clean] = new_freq
        self.trie.insert(clean, new_freq)
        self.unaccented_trie.insert(clean, new_freq, key=remove_accents(clean))
        self.radix.insert(clean, new_freq)
        self.bigram.train_sentence(clean)

    def get_game_idioms(self, level: str = "basic") -> list[dict]:
        """Lọc ca dao/tục ngữ theo cấp độ (basic / intermediate / advanced)."""
        return [item for item in self.idioms if item.get("level") == level]

    def generate_fill_in_blank(self, level: str = "basic") -> dict | None:
        """
        Sinh 1 câu hỏi điền từ còn thiếu:
        - basic: ẩn 1 từ
        - intermediate: ẩn 2 hoặc 3 từ
        - advanced: ẩn 4 hoặc 5 từ
        """
        pool = self.get_game_idioms(level)
        if not pool:
            pool = self.idioms
        if not pool:
            return None

        item = random.choice(pool)
        words = item["text"].split()
        total_words = len(words)

        if level == "basic":
            num_blanks = 1
        elif level == "intermediate":
            num_blanks = random.choice([2, 3])
        else:
            num_blanks = random.choice([4, 5])

        num_blanks = min(num_blanks, max(1, total_words - 1))
        blank_indices = sorted(random.sample(range(total_words), num_blanks))
        blank_set = set(blank_indices)

        masked_words = ["___" if i in blank_set else w for i, w in enumerate(words)]
        answers = [words[i] for i in blank_indices]
        
        meaning = item.get("meaning", "").strip()
        hint = meaning if meaning else (
            "Gợi ý chữ cái đầu: " + ", ".join(w[0].upper() + "..." for w in answers)
        )

        return {
            "level": level,
            "question": " ".join(masked_words),
            "answers": answers,
            "full_text": item["text"],
            "meaning": hint,   # Dùng làm gợi ý ngay cả khi meaning gốc bị trống
            "blank_count": num_blanks,
        }
        

    def benchmark_trees(self, test_prefixes: list[str] | None = None) -> dict:
        """Số liệu so sánh Trie vs Radix Tree cho Dashboard."""
        prefixes = test_prefixes or ["c", "ch", "h", "có", "ăn", "người", "uống", "lá"]

        t0 = time.perf_counter()
        for p in prefixes:
            self.trie.suggest(p, 5)
        trie_ms = (time.perf_counter() - t0) * 1000

        t1 = time.perf_counter()
        for p in prefixes:
            self.radix.suggest(p, 5)
        radix_ms = (time.perf_counter() - t1) * 1000

        return {
            "total_entries": len(self.word_freq),
            "trie_nodes": self.trie.node_count,
            "radix_nodes": self.radix.node_count,
            "node_reduction_pct": round(
                (1 - self.radix.node_count / max(1, self.trie.node_count)) * 100, 2
            ),
            "trie_query_ms": round(trie_ms, 4),
            "radix_query_ms": round(radix_ms, 4),
        }


engine = ViTypeSuggestionEngine()
suggest_words = engine.suggest_words