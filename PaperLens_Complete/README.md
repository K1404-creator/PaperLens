# PaperLens — AI-powered research paper exploration

PaperLens is a local, CPU-friendly research workspace for building a searchable PDF library, retrieving page-level evidence, producing extractive summaries and comparing research papers with transparent heuristics.

## Features

- Multi-PDF upload and page-aware text extraction with PyMuPDF
- Overlapping page-bounded passages, preserving original PDF page numbers
- Semantic retrieval using Sentence Transformers (`all-MiniLM-L6-v2`) and FAISS CPU
- Persistent local FAISS index and extracted-paper library across app restarts
- Evidence panel that displays selected sentences from retrieved passages with source filename and page
- Extractive summaries that select existing source sentences
- Two-paper comparison: frequent terms plus heuristic scans for methods, datasets, results/metrics and limitations
- Retrieval evaluation script for manually labelled queries: Precision@K and Recall@K
- Streamlit dashboard with library, search, summaries, comparison and evaluation views

## Windows setup (PowerShell)

Open this folder in VS Code. In the terminal, run:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local URL shown in the terminal (normally `http://localhost:8501`). If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in that terminal, then activate again.

The first run downloads the embedding model from Hugging Face and therefore needs internet access. Subsequent runs can use the cached model. CPU-only execution is supported; indexing large collections will take longer.

## How to use

1. Start the app and upload one or more text-based research PDFs in the sidebar.
2. Click **Process and save papers**. The app extracts page text, creates passages, embeds them and saves the local index.
3. Search with a research question. Inspect the retrieved passage, filename and PDF page.
4. Use the evidence-based response as a navigation aid, then verify each statement in the original PDF.
5. Use Summaries for extractive overviews and Compare for heuristic side-by-side scans.
6. Restart the app whenever you want; the saved library and index are loaded automatically.

## Retrieval evaluation (do not invent labels)

The app displays a passage ID with every search result. After manually judging which passages are relevant to a query, edit `evaluation/queries.json`:

```json
{
  "top_k": 5,
  "queries": [
    {"query": "Which dataset is used?", "relevant_passage_ids": [0, 4]},
    {"query": "What limitations are discussed?", "relevant_passage_ids": [7]}
  ]
}
```

Then run from the project root:

```powershell
python evaluation/evaluate.py
```

The script reports macro Precision@K and Recall@K. Passage IDs correspond to the currently saved index; if you rebuild the index, review and refresh the labels. Metrics are not meaningful until the relevance judgements are manually checked.

## Project structure

```text
PaperLens/
├── app.py
├── requirements.txt
├── README.md
├── modules/
│   ├── pdf_processor.py
│   ├── text_cleaner.py
│   ├── chunker.py
│   ├── embeddings.py
│   ├── vector_store.py
│   ├── search.py
│   ├── summarizer.py
│   └── comparison.py
├── data/
│   ├── uploads/       # local PDFs (ignored by Git)
│   └── processed/    # extracted text, FAISS index and metadata (ignored by Git)
└── evaluation/
    ├── queries.json
    └── evaluate.py
```

## Design and limitations (important for honest reporting)

- **Not an LLM chatbot:** evidence responses are selected sentences from retrieved passages, not generated answers.
- **Extractive summaries:** selected sentences come from the source paper; they may not form a perfectly coherent abstract.
- **Heuristic comparison:** section scans use cue phrases and frequent-word overlap. They do not reliably understand scientific methods or validate reported metrics.
- **No OCR:** scanned/image-only PDFs may return no text and are skipped with a warning.
- **Extraction caveats:** multi-column layouts, equations, tables and unusual PDF encodings can affect extracted text.
- **Similarity scores:** ranking signals only; they are not probabilities, truth scores or evaluation metrics.
- **Evaluation:** no benchmark result is claimed until a manually labelled query set has been evaluated.
- **Local storage:** PDFs, extracted text and the index are stored under `data/`. Do not upload confidential papers to a public repository.

## Suggested resume description (only after you run and verify it)

**PaperLens — Semantic Research Paper Explorer:** Built a local research-paper workspace using PyMuPDF, Sentence Transformers and FAISS for persistent page-aware semantic retrieval, evidence-linked passage inspection, extractive summarisation and heuristic paper comparison; added a labelled-query evaluation workflow reporting Precision@K and Recall@K.

Do not add performance numbers until you have measured them on a documented, manually labelled test set.
