from __future__ import annotations

from .embeddings import bm25_scores, cosine, embed_texts, tokenize
from .knowledge import rules


def rrf_fuse(rank_lists: list[list[int]], k: int = 60) -> list[tuple[int, float]]:
    scores: dict[int, float] = {}
    for ranking in rank_lists:
        for rank, idx in enumerate(ranking, start=1):
            scores[idx] = scores.get(idx, 0.0) + 1.0 / (k + rank)
    return sorted(scores.items(), key=lambda item: item[1], reverse=True)


def rerank(query: str, chunks: list[dict]) -> list[dict]:
    q = set(tokenize(query))
    scored = []
    for chunk in chunks:
        overlap = len(q & set(tokenize(chunk["text"])))
        scored.append((overlap, chunk))
    scored.sort(key=lambda item: item[0], reverse=True)
    return [item[1] for item in scored]


async def hybrid_search(query: str, chunks: list[dict]) -> list[dict]:
    if not chunks:
        return []
    cfg = rules().get("search", {})
    top_k = int(cfg.get("topK", 8))
    rrf_k = int(cfg.get("rrfK", 60))
    query_vec = (await embed_texts([query]))[0]
    vector_rank = sorted(range(len(chunks)), key=lambda i: cosine(query_vec, chunks[i]["embedding"]), reverse=True)
    lexical = bm25_scores(query, [chunk["text"] for chunk in chunks])
    lexical_rank = sorted(range(len(chunks)), key=lambda i: lexical[i], reverse=True)
    fused = rrf_fuse([vector_rank, lexical_rank], k=rrf_k)
    selected = [chunks[idx] | {"score": score} for idx, score in fused[: top_k * 2]]
    return rerank(query, selected)[:top_k]
