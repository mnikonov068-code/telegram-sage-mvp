from __future__ import annotations

import httpx

from .db import get_setting, list_chunks
from .knowledge import load_kb
from .search import hybrid_search


def extractive_answer(question: str, hits: list[dict]) -> dict:
    if not hits:
        return {
            "answer": "В канале не нашлось фрагментов по этому вопросу. Уточните формулировку или загрузите больше постов.",
            "citations": [],
        }
    lines = ["По материалам канала:"]
    citations = []
    for hit in hits[:4]:
        quote = hit["text"].strip().replace("\n", " ")
        if len(quote) > 280:
            quote = quote[:277] + "…"
        cite = {
            "quote": quote,
            "url": hit.get("url"),
            "timecode": hit.get("timecode"),
            "message_id": hit.get("message_id"),
        }
        citations.append(cite)
        stamp = f" [{hit['timecode']}]" if hit.get("timecode") else ""
        link = hit.get("url") or f"пост {hit.get('message_id')}"
        lines.append(f"«{quote}» — {link}{stamp}")
    lines.append("Если нужно, уточните вопрос — найду соседние фрагменты.")
    return {"answer": "\n\n".join(lines), "citations": citations}


async def answer_question(question: str) -> dict:
    hits = await hybrid_search(question, list_chunks())
    api_key = get_setting("llm_api_key")
    if not api_key:
        result = extractive_answer(question, hits)
        result["hits"] = hits
        return result

    kb = load_kb()
    style = " ".join(rule["description"] for rule in kb.get("copywriting", {}).get("rules", [])[:4])
    context = "\n\n".join(
        f"[{i+1}] {hit['text']}\nИсточник: {hit.get('url') or hit.get('message_id')} {hit.get('timecode') or ''}"
        for i, hit in enumerate(hits)
    )
    prompt = (
        "Отвечай только по фрагментам канала. Если ответа нет — так и скажи. "
        "Добавляй цитаты и ссылки на посты/тайм-коды. "
        f"{style}\n\nВопрос: {question}\n\nФрагменты:\n{context}"
    )
    base = get_setting("llm_base_url", "https://openrouter.ai/api/v1").rstrip("/")
    model = get_setting("llm_model", "openai/gpt-4o-mini")
    async with httpx.AsyncClient(timeout=90) as client:
        response = await client.post(
            f"{base}/chat/completions",
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json={"model": model, "messages": [{"role": "user", "content": prompt}]},
        )
        response.raise_for_status()
        text = response.json()["choices"][0]["message"]["content"]
    citations = [
        {
            "quote": hit["text"][:280],
            "url": hit.get("url"),
            "timecode": hit.get("timecode"),
            "message_id": hit.get("message_id"),
        }
        for hit in hits[:4]
    ]
    return {"answer": text, "citations": citations, "hits": hits}
