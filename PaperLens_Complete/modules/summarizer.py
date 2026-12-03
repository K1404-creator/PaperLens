import re
from collections import Counter
from modules.text_cleaner import clean_text
STOPWORDS = set("a an the and or but if then of in on at to for from by with is are was were be been this that these those it its as we our their they can could may might will would".split())

def extractive_summary(text, sentence_count=6):
    text = clean_text(text)
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if len(s.split()) >= 8]
    if not sentences: return ""
    words = re.findall(r"[A-Za-z][A-Za-z'-]+", text.lower())
    freq = Counter(w for w in words if w not in STOPWORDS and len(w) > 2)
    scored = []
    for i, sentence in enumerate(sentences):
        tokens = re.findall(r"[A-Za-z][A-Za-z'-]+", sentence.lower())
        score = sum(freq[t] for t in tokens if t not in STOPWORDS) / max(len(tokens), 1)
        scored.append((score, i, sentence))
    chosen = sorted(sorted(scored, reverse=True)[:sentence_count], key=lambda x: x[1])
    return " ".join(x[2] for x in chosen)
