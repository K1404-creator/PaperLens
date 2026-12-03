import re
from collections import Counter

SECTIONS = {
 "Methods": ["method", "methodology", "proposed approach", "architecture", "model", "we use", "we propose"],
 "Datasets": ["dataset", "data set", "corpus", "benchmark", "we collected", "training data"],
 "Results / metrics": ["accuracy", "precision", "recall", "f1", "f-score", "auc", "roc", "results", "performance"],
 "Limitations": ["limitation", "limitations", "future work", "drawback", "challenge", "however", "threats to validity"]
}

def _keywords(text, limit=12):
    words = re.findall(r"[A-Za-z][A-Za-z'-]{3,}", text.lower())
    ignored = set("this that with from have were their about into using based results method methods paper study studies which these those between through also more than been have will they them were when where what such".split())
    return [w for w, _ in Counter(x for x in words if x not in ignored).most_common(limit)]

def _extract_section(text, cues, limit=650):
    sentences = re.split(r"(?<=[.!?])\s+", text)
    hits = [s.strip() for s in sentences if any(cue in s.lower() for cue in cues) and len(s.split()) > 5]
    return " ".join(hits[:3])[:limit] if hits else "Not confidently identified from extracted text."

def compare_documents(text_a, text_b):
    a, b = _keywords(text_a), _keywords(text_b)
    shared = sorted(set(a) & set(b))
    return {"shared_keywords": shared, "keywords_a": a, "keywords_b": b,
      "word_count_a": len(text_a.split()), "word_count_b": len(text_b.split()),
      "sections": {name: {"paper_a": _extract_section(text_a, cues), "paper_b": _extract_section(text_b, cues)} for name, cues in SECTIONS.items()},
      "note": "These are heuristic text matches, not verified scientific claims. Check each extracted statement in its source paper."}
