def semantic_search(vector_store, query_vector, top_k=5):
    return vector_store.search(query_vector, top_k)

def evidence_answer(results, max_sentences=5):
    """Return selected source sentences, not an LLM-generated answer."""
    import re
    seen, selected = set(), []
    for item in results:
        for sentence in re.split(r"(?<=[.!?])\s+", item.get("text", "")):
            sentence = sentence.strip()
            key = re.sub(r"\W+", " ", sentence.lower())
            if len(sentence.split()) >= 7 and key not in seen:
                selected.append({"text": sentence, "source": item.get("source", "Unknown"), "page": item.get("page", "—"), "score": item.get("score", 0)})
                seen.add(key)
                if len(selected) >= max_sentences: return selected
    return selected
