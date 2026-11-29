"""Bounded local lexical ranking; scores are retrieval hints, never validity proofs."""

from __future__ import annotations

import math
import re
from collections import Counter

from research_models import PaperRecord

STOPWORDS = set("a an the of in on for to and or with is are what how does do research papers studies".split())


def tokens(text: str) -> list[str]:
    return [word for word in re.findall(r"[^\W_]+", text.casefold()) if len(word) > 1 and word not in STOPWORDS]


def rank_scientific_papers(papers: list[PaperRecord], query: str) -> list[PaperRecord]:
    """BM25 over titles and abstracts, preferring usable abstracts; stable ties."""
    terms = set(tokens(query))
    documents = [tokens(p.title + " " + p.title + " " + (p.abstract or "")) for p in papers]
    average = sum(map(len, documents)) / max(1, len(documents)) or 1
    frequency = Counter(term for doc in documents for term in set(doc))

    def score(index):
        counts = Counter(documents[index])
        value = 0.0
        for term in terms:
            tf = counts[term]
            idf = math.log(1 + (len(papers) - frequency[term] + 0.5) / (frequency[term] + 0.5))
            value += idf * tf * 2.2 / (tf + 1.2 * (0.25 + 0.75 * len(documents[index]) / average))
        return (bool(papers[index].abstract), value)

    return [papers[index] for index in sorted(range(len(papers)), key=score, reverse=True)]


def assess_scientific_evidence(papers: list[PaperRecord], query: str) -> dict:
    """Advisory sufficiency only; lexical overlap cannot establish direct support."""
    terms = set(tokens(query))
    usable = [p for p in papers if p.abstract]
    matching = [p for p in usable if terms and len(terms & set(tokens(p.title + " " + p.abstract))) / len(terms) >= 0.5]
    return {"usable_abstracts": len(usable), "lexically_related_papers": len(matching),
            "suggest_supplement": len(matching) < 3,
            "limitations": "Lexical hint only; assess direct support, independence, aspect coverage and diversity yourself. "
                            "Two strong papers may suffice. English queries help with English abstracts; no multilingual semantic guarantee. "
                            "Never infer findings from titles or treat paper count as proof."}
