from __future__ import annotations

import json

from .chunking import chunk_text
from .db import posts_for_index, replace_chunks
from .embeddings import embed_texts
from .transcribe import transcribe_file


async def transcribe_pending() -> dict:
    done = 0
    from .db import list_posts, upsert_post

    for post in list_posts():
        if post["kind"] in {"voice", "video", "video_note"} and not (post.get("transcript") or "").strip():
            text, timecode = await transcribe_file(post.get("media_path") or "")
            post["transcript"] = text
            if timecode:
                post["tags"] = f"{post.get('tags') or ''},{timecode}".strip(",")
            upsert_post({key: post[key] for key in ("channel", "message_id", "date", "kind", "text", "media_path", "transcript", "url", "tags")})
            done += 1
    return {"transcribed": done}


async def rebuild_index() -> dict:
    raw_chunks = []
    for post in posts_for_index():
        body = (post.get("transcript") or post.get("text") or "").strip()
        timecode = None
        tags = post.get("tags") or ""
        if ":" in tags:
            maybe = tags.split(",")[-1]
            if len(maybe) == 5 and maybe[2] == ":":
                timecode = maybe
        for chunk in chunk_text(body, timecode):
            raw_chunks.append({"post_id": post["id"], **chunk})
    vectors = await embed_texts([item["text"] for item in raw_chunks]) if raw_chunks else []
    stored = []
    for item, vector in zip(raw_chunks, vectors):
        stored.append({**item, "embedding": json.dumps(vector)})
    replace_chunks(stored)
    return {"chunks": len(stored)}
