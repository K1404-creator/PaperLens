"""Evaluate semantic retrieval with manually labelled passage IDs.

Run from the project root: python evaluation/evaluate.py
Each query: {"query": "...", "relevant_passage_ids": [0, 3]}
Passage IDs refer to the stable order in data/processed/passages.json after indexing.
"""
import json
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from modules.embeddings import EmbeddingModel
from modules.vector_store import VectorStore

CONFIG = Path(__file__).with_name("queries.json")
INDEX_DIR = ROOT / "data" / "processed" / "index"
data = json.loads(CONFIG.read_text(encoding="utf-8"))
queries = data.get("queries", [])
if not queries:
    raise SystemExit("No labelled queries. Add queries and relevant_passage_ids to evaluation/queries.json first.")
store = VectorStore.load(INDEX_DIR)
if store.index is None:
    raise SystemExit("No saved FAISS index. Run PaperLens and process PDFs first.")
model = EmbeddingModel()
k = int(data.get("top_k", 5))
precisions, recalls = [], []
for row in queries:
    q = row["query"].strip()
    relevant = set(map(int, row.get("relevant_passage_ids", [])))
    if not q or not relevant:
        print(f"Skipping incomplete query: {row}"); continue
    hits = model.encode([q])
    results = store.search(hits, k)
    retrieved = {int(x["passage_id"]) for x in results}
    p = len(retrieved & relevant) / max(len(retrieved), 1)
    r = len(retrieved & relevant) / len(relevant)
    precisions.append(p); recalls.append(r)
    print(f"Query: {q}\n  Precision@{k}: {p:.3f} | Recall@{k}: {r:.3f} | relevant found: {len(retrieved & relevant)}/{len(relevant)}")
if not precisions:
    raise SystemExit("No valid labelled queries were evaluated.")
print(f"\nMacro Precision@{k}: {sum(precisions)/len(precisions):.3f}")
print(f"Macro Recall@{k}:    {sum(recalls)/len(recalls):.3f}")
