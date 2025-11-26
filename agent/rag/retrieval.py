import os
import glob
from rank_bm25 import BM25Okapi
import re


class LocalRetriever:
    def __init__(self, docs_dir="docs"):
        self.docs_dir = docs_dir
        self.chunks = []
        self.corpus_tokenized = []
        self.bm25 = None

        # Build index on init
        self._load_and_chunk_docs()
        self._build_index()

    def _load_and_chunk_docs(self):
        """
        Reads all .md files in docs/ and splits them into paragraph-level chunks.
        Assigns a unique ID like 'filename::chunkN'.
        """
        file_paths = glob.glob(os.path.join(self.docs_dir, "*.md"))

        for path in file_paths:
            filename = os.path.basename(path).replace(".md", "")
            with open(path, "r", encoding="utf-8") as f:
                text = f.read()

            # Split by double newline to get paragraphs/sections
            raw_chunks = text.split("\n\n")

            for i, content in enumerate(raw_chunks):
                content = content.strip()
                if not content:
                    continue

                chunk_id = f"{filename}::chunk{i}"
                self.chunks.append({
                    "id": chunk_id,
                    "content": content,
                    "source": filename
                })

    def _tokenize(self, text):
        # Simple whitespace tokenizer + lowercase
        return text.lower().split()

    def _build_index(self):
        if not self.chunks:
            print("Warning: No documents found to index.")
            return

        self.corpus_tokenized = [self._tokenize(chunk["content"]) for chunk in self.chunks]
        self.bm25 = BM25Okapi(self.corpus_tokenized)

    def search(self, query: str, k: int = 3):
        """
        Returns top-k chunks with scores.
        """
        if not self.bm25:
            return []

        tokenized_query = self._tokenize(query)
        # Get scores for all chunks
        scores = self.bm25.get_scores(tokenized_query)

        # Pair scores with chunks
        scored_chunks = []
        for i, score in enumerate(scores):
            # arbitrary threshold to filter noise, though 0.0 is fine for BM25
            if score > 0:
                chunk_data = self.chunks[i].copy()
                chunk_data["score"] = float(score)
                scored_chunks.append(chunk_data)

        # Sort by score descending
        scored_chunks.sort(key=lambda x: x["score"], reverse=True)

        return scored_chunks[:k]


if __name__ == "__main__":
    # Test the retriever
    print("Initializing Retriever...")
    retriever = LocalRetriever()

    # Test Query: Policy question
    q = "return policy for beverages"
    print(f"\nQuery: {q}")
    results = retriever.search(q)

    for res in results:
        print(f"[{res['score']:.2f}] {res['id']}: {res['content'][:50]}...")