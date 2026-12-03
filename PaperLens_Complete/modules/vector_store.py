import json
from pathlib import Path
import faiss
import numpy as np

class VectorStore:
    """Cosine-similarity FAISS index with JSON-serializable passage metadata."""
    def __init__(self):
        self.index = None
        self.metadata = []

    def build(self, vectors, metadata):
        vectors = np.asarray(vectors, dtype="float32")
        if vectors.ndim != 2 or len(vectors) != len(metadata):
            raise ValueError("Vectors and metadata must have matching lengths.")
        if len(vectors) == 0:
            raise ValueError("Cannot build an index without vectors.")
        faiss.normalize_L2(vectors)
        self.index = faiss.IndexFlatIP(vectors.shape[1])
        self.index.add(vectors)
        self.metadata = list(metadata)

    def search(self, query_vector, top_k=5):
        if self.index is None or not self.metadata:
            return []
        query = np.asarray(query_vector, dtype="float32").reshape(1, -1).copy()
        faiss.normalize_L2(query)
        scores, indices = self.index.search(query, min(max(1, int(top_k)), len(self.metadata)))
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx >= 0:
                item = dict(self.metadata[int(idx)])
                item["score"] = float(score)
                item["passage_id"] = int(idx)
                results.append(item)
        return results

    def save(self, directory):
        directory = Path(directory); directory.mkdir(parents=True, exist_ok=True)
        if self.index is None: raise ValueError("No index to save.")
        faiss.write_index(self.index, str(directory / "papers.faiss"))
        (directory / "passages.json").write_text(json.dumps(self.metadata, ensure_ascii=False, indent=2), encoding="utf-8")

    @classmethod
    def load(cls, directory):
        directory = Path(directory); obj = cls()
        index_path, meta_path = directory / "papers.faiss", directory / "passages.json"
        if not index_path.exists() or not meta_path.exists(): return obj
        obj.index = faiss.read_index(str(index_path))
        obj.metadata = json.loads(meta_path.read_text(encoding="utf-8"))
        return obj
