import fitz

def extract_pdf(file_bytes: bytes):
    """Extract selectable PDF text by page. Scanned-page OCR is intentionally not included."""
    pages = []
    with fitz.open(stream=file_bytes, filetype="pdf") as pdf:
        for page_number, page in enumerate(pdf, start=1):
            pages.append({"page": page_number, "text": page.get_text("text") or ""})
    return pages
