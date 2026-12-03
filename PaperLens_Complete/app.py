from pathlib import Path
import json, html, re, hashlib
import streamlit as st
from modules.pdf_processor import extract_pdf
from modules.chunker import chunk_pages
from modules.embeddings import EmbeddingModel
from modules.vector_store import VectorStore
from modules.search import semantic_search, evidence_answer
from modules.summarizer import extractive_summary
from modules.comparison import compare_documents

ROOT = Path(__file__).parent
DATA = ROOT / "data"
UPLOADS = DATA / "uploads"
PROCESSED = DATA / "processed"
INDEX_DIR = PROCESSED / "index"
DOCS_FILE = PROCESSED / "documents.json"
for folder in (UPLOADS, PROCESSED): folder.mkdir(parents=True, exist_ok=True)

st.set_page_config(page_title="PaperLens | Research workspace", page_icon="📚", layout="wide")
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
:root{--ink:#182238;--muted:#697589;--line:#e7eaf0;--accent:#5557d9}
html,body,[class*="css"]{font-family:'DM Sans',sans-serif}.stApp{background:#f7f8fc;color:var(--ink)}
.block-container{padding-top:1.4rem;padding-bottom:3rem;max-width:1440px}h1,h2,h3{font-family:'Manrope',sans-serif;letter-spacing:-.03em}
[data-testid="stSidebar"]{background:#fff;border-right:1px solid var(--line)}
.hero{padding:1.7rem 1.9rem;border-radius:20px;color:white;background:linear-gradient(115deg,#22264b,#4548a9 60%,#7273e9);margin-bottom:1.2rem}
.kicker{text-transform:uppercase;letter-spacing:.13em;font-size:.72rem;opacity:.8;font-weight:700}.hero h1{color:white;margin:.4rem 0;font-size:2.05rem}.hero p{opacity:.9;margin:0;max-width:800px}
.metric{background:white;border:1px solid var(--line);border-radius:15px;padding:1rem 1.1rem;min-height:98px}.metric small{color:#737d90;text-transform:uppercase;letter-spacing:.07em;font-weight:700}.metric strong{display:block;font:800 1.7rem Manrope;color:#1d2740;margin-top:.2rem}
.result{background:white;border:1px solid var(--line);border-radius:14px;padding:1rem 1.1rem;margin:.6rem 0}.muted{color:#778196;font-size:.84rem}.score{display:inline-block;background:#eeefff;color:#4546b5;border-radius:20px;padding:.2rem .6rem;font-size:.75rem;font-weight:700}
div.stButton>button{border-radius:10px;font-weight:700;min-height:2.5rem}div.stButton>button[kind="primary"]{background:#5557d9;border-color:#5557d9}
.stTabs [data-baseweb="tab"]{font-weight:650;padding:.7rem 1rem}footer{visibility:hidden}
</style>
""", unsafe_allow_html=True)

@st.cache_resource
def embedder(): return EmbeddingModel()

def load_documents():
    if DOCS_FILE.exists():
        try: return json.loads(DOCS_FILE.read_text(encoding="utf-8"))
        except Exception: return {}
    return {}

def persist_documents(docs):
    DOCS_FILE.write_text(json.dumps(docs, ensure_ascii=False), encoding="utf-8")

def make_chunks(docs):
    return [chunk for name, pages in docs.items() for chunk in chunk_pages(name, pages)]

def rebuild_index(docs):
    chunks = make_chunks(docs)
    if not chunks: return None, chunks
    vectors = embedder().encode([x["text"] for x in chunks])
    store = VectorStore(); store.build(vectors, chunks); store.save(INDEX_DIR)
    return store, chunks

def get_store():
    store = VectorStore.load(INDEX_DIR)
    return store if store.index is not None else None

if "documents" not in st.session_state: st.session_state.documents = load_documents()
if "store" not in st.session_state: st.session_state.store = get_store()
if "chunks" not in st.session_state: st.session_state.chunks = make_chunks(st.session_state.documents)
if "search_results" not in st.session_state: st.session_state.search_results = []
if "last_query" not in st.session_state: st.session_state.last_query = ""

with st.sidebar:
    st.markdown("## 📚 PaperLens")
    st.caption("Your local research reading workspace")
    st.divider()
    uploads = st.file_uploader("Add research PDFs", type=["pdf"], accept_multiple_files=True)
    if st.button("＋ Process and save papers", type="primary", use_container_width=True, disabled=not uploads):
        docs = dict(st.session_state.documents); errors=[]; progress=st.progress(0)
        for i, file in enumerate(uploads):
            try:
                raw=file.getvalue(); pages=extract_pdf(raw)
                if not any(p["text"].strip() for p in pages):
                    errors.append(f"{file.name}: no selectable text (possibly scanned PDF).")
                else:
                    # Preserve same-name files without silently overwriting a different PDF.
                    digest=hashlib.sha1(raw).hexdigest()[:8]
                    name=file.name
                    if name in docs and docs[name] != pages: name=f"{Path(file.name).stem}_{digest}.pdf"
                    (UPLOADS/name).write_bytes(raw); docs[name]=pages
            except Exception as exc: errors.append(f"{file.name}: {exc}")
            progress.progress((i+1)/len(uploads))
        try:
            store,chunks=rebuild_index(docs)
            st.session_state.documents=docs; st.session_state.store=store; st.session_state.chunks=chunks
            persist_documents(docs)
            st.success(f"Saved {len(docs)} paper(s); indexed {len(chunks)} passages.")
        except Exception as exc: st.error(f"Index build failed: {exc}")
        for error in errors: st.warning(error)
    st.divider()
    st.markdown("**Saved library**")
    if st.session_state.documents:
        for name,pages in st.session_state.documents.items(): st.caption(f"📄 {name} · {len(pages)} pages")
        if st.button("Rebuild search index", use_container_width=True):
            with st.spinner("Rebuilding embeddings and index…"):
                try:
                    store,chunks=rebuild_index(st.session_state.documents); st.session_state.store=store; st.session_state.chunks=chunks
                    st.success("Index rebuilt and saved.")
                except Exception as exc: st.error(str(exc))
        if st.button("Clear saved library", use_container_width=True):
            st.session_state.documents={}; st.session_state.chunks=[]; st.session_state.store=None
            persist_documents({})
            if INDEX_DIR.exists():
                for p in INDEX_DIR.glob("*"): p.unlink()
            for p in UPLOADS.glob("*.pdf"): p.unlink()
            st.session_state.search_results=[]; st.rerun()
    else: st.caption("No papers yet. Upload PDFs to begin.")
    st.divider()
    st.caption("PDFs, extracted text and FAISS index are stored locally in this project folder.")

st.markdown("<div class='hero'><div class='kicker'>Research intelligence workspace</div><h1>Read less randomly. Discover more intelligently.</h1><p>Build a searchable paper library, retrieve page-level evidence, compare research themes and create quick extractive summaries.</p></div>",unsafe_allow_html=True)
docs=st.session_state.documents; pages=sum(len(v) for v in docs.values()); chunks=len(st.session_state.chunks); ready=st.session_state.store is not None
cols=st.columns(4)
for col,label,value in zip(cols,["Papers","PDF pages","Search passages","Index status"],[len(docs),pages,chunks,"Ready" if ready else "Not ready"]):
    with col: st.markdown(f"<div class='metric'><small>{label}</small><strong>{value}</strong></div>",unsafe_allow_html=True)
st.write("")
t_search,t_library,t_summary,t_compare,t_eval,t_about=st.tabs(["⌕ Semantic search","▤ Paper library","✦ Summaries","⇄ Compare","◎ Evaluation","ⓘ About"])

with t_search:
    st.subheader("Search your research library")
    st.caption("Ask a question in natural language. Results are ranked by embedding similarity and retain their source page.")
    with st.form("search_form"):
        query=st.text_input("Research question",placeholder="e.g. What limitations are reported for transformer-based methods?")
        c1,c2=st.columns([1,4])
        with c1: top_k=st.select_slider("Results",options=[3,5,7,10],value=5)
        with c2: st.write(""); submitted=st.form_submit_button("Search papers →",type="primary",use_container_width=True)
    if submitted:
        if not query.strip(): st.warning("Enter a question first.")
        elif not ready: st.info("Upload and process papers first.")
        else:
            try:
                with st.spinner("Retrieving relevant passages…"):
                    qv=embedder().encode([query]); st.session_state.search_results=semantic_search(st.session_state.store,qv,top_k); st.session_state.last_query=query
            except Exception as exc: st.error(f"Search failed: {exc}")
    if st.session_state.search_results:
        st.markdown(f"#### Retrieved evidence for: {st.session_state.last_query}")
        for rank,item in enumerate(st.session_state.search_results,1):
            st.markdown(f"<div class='result'><div><b>{rank:02d} · {html.escape(str(item.get('source','Unknown')))}</b> <span class='score'>Similarity {item.get('score',0):.3f}</span></div><div class='muted'>PDF page {item.get('page','—')} · Passage ID {item.get('passage_id','—')}</div><p>{html.escape(str(item.get('text','')))}</p></div>",unsafe_allow_html=True)
        st.markdown("#### Evidence-based response")
        st.caption("The statements below are selected verbatim from retrieved passages; they are not AI-generated claims.")
        for ev in evidence_answer(st.session_state.search_results):
            st.markdown(f"- {ev['text']} **[{ev['source']}, p. {ev['page']}]**")
    elif not ready: st.info("Add PDFs from the sidebar. The first embedding run downloads the small MiniLM model once.")
    else: st.info("Enter a research question to retrieve evidence.")

with t_library:
    st.subheader("Research collection")
    if not docs: st.info("Your library is empty.")
    for name,docpages in docs.items():
        with st.expander(f"📄 {name}"):
            text="\n".join(p.get("text","") for p in docpages); words=len(text.split())
            a,b,c=st.columns(3); a.metric("Pages",len(docpages)); b.metric("Pages with text",sum(bool(p.get('text','').strip()) for p in docpages)); c.metric("Words",f"{words:,}")
            st.write((text[:1800]+"…") if text else "No selectable text.")
    st.caption("The saved library and FAISS index reload when you restart PaperLens. Files remain on this computer unless you move or delete the project folder.")

with t_summary:
    st.subheader("Extractive paper summary")
    if docs:
        name=st.selectbox("Choose a paper",list(docs),key="summary_doc"); n=st.slider("Number of sentences",3,12,6)
        if st.button("Create summary",type="primary"):
            st.session_state.summary_text=extractive_summary("\n".join(p.get("text","") for p in docs[name]),n); st.session_state.summary_name=name
        if st.session_state.get("summary_text"):
            st.markdown(f"**Source: {st.session_state.summary_name}**")
            st.write(st.session_state.summary_text)
            st.caption("Extractive summary: sentences are selected from the source text and may need human editing for context.")
    else: st.info("Upload papers to create summaries.")

with t_compare:
    st.subheader("Compare two papers")
    if len(docs)>=2:
        names=list(docs); ca,cb=st.columns(2)
        with ca: name_a=st.selectbox("Paper A",names,index=0)
        with cb: name_b=st.selectbox("Paper B",names,index=1)
        if name_a==name_b: st.warning("Choose two different papers.")
        else:
            ta="\n".join(p.get("text","") for p in docs[name_a]); tb="\n".join(p.get("text","") for p in docs[name_b]); result=compare_documents(ta,tb)
            x,y=st.columns(2)
            with x: st.markdown(f"**{name_a}**"); st.metric("Words",f"{result['word_count_a']:,}"); st.write("**Frequent terms**"); st.write(", ".join(result['keywords_a']))
            with y: st.markdown(f"**{name_b}**"); st.metric("Words",f"{result['word_count_b']:,}"); st.write("**Frequent terms**"); st.write(", ".join(result['keywords_b']))
            st.markdown("**Shared frequent terms**"); st.write(", ".join(result['shared_keywords']) or "No shared terms found.")
            st.markdown("**Heuristic section-level scan**")
            for section,values in result["sections"].items():
                with st.expander(section):
                    p,q=st.columns(2); p.markdown(f"**Paper A**\n\n{values['paper_a']}"); q.markdown(f"**Paper B**\n\n{values['paper_b']}")
            st.warning(result["note"])
    else: st.info("Add at least two papers to compare them.")

with t_eval:
    st.subheader("Retrieval evaluation")
    st.write("Evaluate search against manually labelled relevant passages. Each query needs a list of relevant passage IDs. The passage IDs are shown beside search results.")
    st.code('''{\n  "queries": [\n    {"query": "What dataset is used?", "relevant_passage_ids": [2, 8]}\n  ]\n}''',language="json")
    st.write("1. Run searches for your test questions. 2. Record the passage IDs that genuinely answer each question. 3. Save the JSON in `evaluation/queries.json`. 4. Run `python evaluation/evaluate.py`.")
    st.caption("Precision@K and Recall@K are only meaningful after you create and verify relevance labels. No benchmark score is claimed by default.")

with t_about:
    st.subheader("How PaperLens works")
    st.markdown("""
    1. **PDF extraction:** PyMuPDF extracts selectable text page by page.
    2. **Chunking:** text is split into overlapping, page-bounded passages.
    3. **Embeddings:** `all-MiniLM-L6-v2` converts passages and questions into vectors on CPU.
    4. **Retrieval:** FAISS inner-product search over normalized vectors returns similar passages.
    5. **Evidence:** selected sentences are displayed with source filename and PDF page.
    6. **Analysis:** extractive summaries and heuristic comparison help with initial review.

    **Privacy:** processing is local after the embedding model has been downloaded. The first model download requires internet access. Uploaded PDFs, extracted text and index files are stored in `data/`.

    **Known limitations:** scanned PDFs need OCR (not included); extraction quality depends on PDF structure; summaries are extractive; comparison is heuristic rather than scientific reasoning; similarity is not factual confidence. Always verify evidence in the original paper.
    """)
