from __future__ import annotations

from .knowledge import rules


def chunk_text(text: str, timecode: str | None = None) -> list[dict]:
    cfg = rules().get("chunking", {})
    max_chars = int(cfg.get("maxChars", 1000))
    overlap = int(cfg.get("overlap", 120))
    one_under = int(cfg.get("onePostOneChunkUnder", 1000))
    clean = (text or "").strip()
    if not clean:
        return []
    if len(clean) <= one_under:
        return [{"text": clean, "start_char": 0, "timecode": timecode}]

    chunks = []
    start = 0
    while start < len(clean):
        end = min(len(clean), start + max_chars)
        chunks.append({"text": clean[start:end], "start_char": start, "timecode": timecode})
        if end >= len(clean):
            break
        start = max(end - overlap, start + 1)
    return chunks
