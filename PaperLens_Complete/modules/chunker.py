from modules.text_cleaner import clean_text

def chunk_pages(filename, pages, chunk_words=180, overlap=40):
    """Create overlapping, page-bounded chunks so every hit retains its PDF page."""
    chunks = []
    for page in pages:
        words = clean_text(page.get("text", "")).split()
        start = 0
        while start < len(words):
            end = min(start + chunk_words, len(words))
            passage = " ".join(words[start:end]).strip()
            if passage:
                chunks.append({"source": filename, "page": int(page.get("page", 1)), "text": passage})
            if end == len(words): break
            start = max(end - overlap, start + 1)
    return chunks
