import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

VECTOR_FILE = "vector.npy"

def load_blocks():
    blocks = np.load(VECTOR_FILE, allow_pickle=True)
    return blocks

def build_block_texts(blocks):
    block_texts = []
    for block in blocks:
        combined = " ".join(block['texts'])
        block_texts.append(combined)
    return block_texts

def search(query, blocks, vectorizer, tfidf_matrix, top_k=1):
    subqueries = [q.strip() for q in query.split(" и ")] 
    query_vecs = vectorizer.transform(subqueries)

    sim_matrix = cosine_similarity(query_vecs, tfidf_matrix)

    scores = sim_matrix.sum(axis=0)
    top_indices = scores.argsort()[::-1][:top_k]

    results = [(blocks[i], scores[i]) for i in top_indices if scores[i] > 0]
    return results

def display_block(block):
    print(f"\n📝 {block['title']}\n")
    for t in block['texts']:
        print(t + "\n")
    for code in block['codes']:
        print(f"`python\n{code}\n```\n")
    for img in block['images']:
        print(f"🖼️ {img}\n")

def main():
    blocks = load_blocks()

    block_texts = build_block_texts(blocks)
    vectorizer = TfidfVectorizer()
    tfidf_matrix = vectorizer.fit_transform(block_texts)

    print("🔎 Введите запрос:")
    while True:
        query = input("> ").strip()
        if query.lower() in ["exit", "quit"]:
            break
        results = search(query, blocks, vectorizer, tfidf_matrix)
        if results:
            best_block, score = results[0]
            print(f"[Сходство: {score:.2f}]")
            display_block(best_block)
        else:
            print("⚠️ Ничего не найдено")

if __name__ == "__main__":
    main()