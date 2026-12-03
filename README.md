# PaperLens 📄

**PaperLens** is an AI-powered research paper exploration platform that helps users search, understand, summarize, and compare research papers.

## Features
- Upload and process research papers in PDF format.
- Semantic search using Sentence Transformers and FAISS.
- Retrieve relevant passages with paper and page references.
- Extractive text summarization.
- Compare research papers using keyword analysis.
- Evaluate retrieval performance using Precision@K and Recall@K.

## Tech Stack
Python · Streamlit · Sentence Transformers · FAISS · PyMuPDF · NumPy · Scikit-learn

## Run Locally

```bash
git clone https://github.com/K1404-creator/PaperLens.git
cd PaperLens

python -m venv venv

# Windows
venv\Scripts\activate

pip install -r requirements.txt
python -m streamlit run app.py
```

Open `http://localhost:8501` in your browser.

## Project Limitations
- Scanned PDF OCR is not currently supported.
- Summaries are extractive.
- Paper comparisons use keyword-based analysis.
- Retrieval evaluation requires labelled test data.

## Author
**Your Name**

B.Tech – Computer Science and Engineering (AI & ML)
