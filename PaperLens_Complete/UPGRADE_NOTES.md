# PaperLens complete upgrade

This package consolidates the redesigned Streamlit UI with persistent local storage, reloadable FAISS index, improved passage chunking, evidence sentence extraction with page references, heuristic structured comparison and a working labelled retrieval evaluation script.

The original project modules and dependency stack remain CPU-friendly. The project deliberately does not claim OCR, LLM-generated answers, deep scientific reasoning or benchmark scores.

## Existing project replacement

1. Stop the currently running Streamlit app (`Ctrl+C`).
2. Back up your current `PaperLens` folder if it contains anything you need.
3. Copy the contents of this package's `PaperLens_Complete` folder into your existing `PaperLens` project and choose **Replace** for project files. Keep your existing `venv` folder; it is not included here.
4. Keep unrelated folders (for example Java coursework) outside the PaperLens project root/repository.
5. Run the PowerShell commands in README.

Your previous session-only papers are not automatically migrated. Upload them once in the upgraded app; they will then be saved locally and reload on restart.
