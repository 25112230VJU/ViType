from core.word_suggestion import engine


def main():
    print("=== 1. GRAMMARLY: AUTOCOMPLETE (TRIE TOP-K CÓ DẤU & KHÔNG DẤU) ===")
    print("Gõ 'có':", engine.suggest_words("có"))
    print("Gõ 'ăn':", engine.suggest_words("ăn"))
    print("Gõ 'hoc' (không dấu):", engine.suggest_words("hoc"))
    print("Gõ 'di' (đ -> d):", engine.suggest_words("di"))

    print("\n=== 2. GRAMMARLY: DỰ ĐOÁN TỪ TIẾP THEO (BIGRAM) ===")
    print("Sau từ 'ăn':", engine.predict_next_word("ăn"))
    print("Sau từ 'học':", engine.predict_next_word("học"))

    print("\n=== 3. GRAMMARLY: HỌC TỪ MỚI ===")
    engine.learn_new_word("vitype tuyệt vời")
    print("Sau khi học 'vitype tuyệt vời', gõ 'vit':", engine.suggest_words("vit"))

    print("\n=== 4. GAME: DỮ LIỆU THEO CẤP ĐỘ ===")
    print("Ca dao basic:", len(engine.get_game_idioms("basic")), "câu")
    print("Ca dao intermediate:", len(engine.get_game_idioms("intermediate")), "câu")
    print("Ca dao advanced:", len(engine.get_game_idioms("advanced")), "câu")
    print("Demo Dễ:", engine.generate_fill_in_blank("basic"))
    print("Demo Trung bình:", engine.generate_fill_in_blank("intermediate"))
    print("Demo Khó:", engine.generate_fill_in_blank("advanced"))

    print("\n=== 5. DASHBOARD: SO SÁNH TRIE VS RADIX TREE ===")
    stats = engine.benchmark_trees()
    for k, v in stats.items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()