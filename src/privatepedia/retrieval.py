from __future__ import annotations

import math
from collections import Counter

from .config import RetrievalConfig
from .indexer import hashed_semantic_vector
from .models import Note
from .obsidian import tokenize


def cosine_similarity(left: list[float], right: list[float]) -> float:
    if not left or not right:
        return 0.0
    return sum(a * b for a, b in zip(left, right))


def bm25_score(query_tokens: list[str], note: Note, doc_freq: dict[str, int], doc_count: int, avg_doc_len: float) -> float:
    if not query_tokens or not note.tokens:
        return 0.0
    k1 = 1.5
    b = 0.75
    counts = Counter(note.tokens)
    score = 0.0
    doc_len = len(note.tokens)
    for token in query_tokens:
        tf = counts.get(token, 0)
        if not tf:
            continue
        df = doc_freq.get(token, 0)
        idf = math.log(1 + (doc_count - df + 0.5) / (df + 0.5))
        denom = tf + k1 * (1 - b + b * (doc_len / max(avg_doc_len, 1.0)))
        score += idf * ((tf * (k1 + 1)) / denom)
    return score


def extract_snippet(note: Note, query_tokens: list[str], snippet_chars: int) -> str:
    text = " ".join(note.content.split())
    if not text:
        return ""
    if not query_tokens:
        return text[:snippet_chars]
    lowered = text.lower()
    positions = [lowered.find(token) for token in query_tokens if lowered.find(token) != -1]
    if not positions:
        return text[:snippet_chars]
    start = max(min(positions) - snippet_chars // 4, 0)
    end = min(start + snippet_chars, len(text))
    return text[start:end].strip()


def structure_score(query_tokens: list[str], query_tags: set[str], note: Note) -> float:
    score = 0.0
    if query_tags:
        shared_tags = query_tags.intersection(note.tags)
        score += 0.4 * len(shared_tags)
    if query_tokens:
        link_hits = sum(1 for link in note.links if any(token in link for token in query_tokens))
        backlink_hits = sum(1 for link in note.backlinks if any(token in link for token in query_tokens))
        score += 0.15 * link_hits
        score += 0.15 * backlink_hits
    score += 0.05 * len(note.backlinks)
    return score


def hybrid_retrieve(index: dict, query: str, config: RetrievalConfig) -> list[dict]:
    notes: list[Note] = index["notes"]
    query_tokens = tokenize(query)
    query_tags = {token[1:] for token in query.split() if token.startswith("#")}
    query_vector = hashed_semantic_vector(query_tokens)
    doc_freq = index["doc_freq"]
    doc_count = max(index["note_count"], 1)
    avg_doc_len = sum(len(note.tokens) for note in notes) / max(len(notes), 1)

    scored = []
    for note in notes:
        keyword = bm25_score(query_tokens, note, doc_freq, doc_count, avg_doc_len)
        semantic = cosine_similarity(query_vector, note.semantic_vector)
        structural = structure_score(query_tokens, query_tags, note)
        score = (
            config.keyword_weight * keyword
            + config.semantic_weight * semantic
            + config.structure_weight * structural
        )
        if score <= 0:
            continue
        scored.append(
            {
                "note_id": note.note_id,
                "title": note.title,
                "path": note.path,
                "score": round(score, 4),
                "keyword_score": round(keyword, 4),
                "semantic_score": round(semantic, 4),
                "structure_score": round(structural, 4),
                "tags": note.tags,
                "links": note.links,
                "backlinks": note.backlinks,
                "snippet": extract_snippet(note, query_tokens, config.snippet_chars),
                "content": note.content,
            }
        )
    scored.sort(key=lambda item: item["score"], reverse=True)
    return scored[: config.top_k]
