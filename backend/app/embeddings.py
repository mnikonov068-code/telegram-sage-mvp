from __future__ import annotations

import hashlib
import math
import re

import httpx
import numpy as np

from .db import get_setting

TOKEN_RE = re.compile(r"[a-zа-яё0-9]+", re.I)


def tokenize(text: str) -> list[str]:
    return TOKEN_RE.findall((text or "").lower().replace("ё", "е"))


def local_embed(text: str, dim: int = 256) -> list[float]:
    vec = np.zeros(dim, dtype=np.float32)
    tokens = tokenize(text)
    if not tokens:
        return vec.tolist()
    for token in tokens:
        digest = hashlib.sha256(token.encode("utf-8")).digest()
        idx = int.from_bytes(digest[:2], "little") % dim
        sign = 1.0 if digest[2] % 2 == 0 else -1.0
        vec[idx] += sign
    norm = float(np.linalg.norm(vec)) or 1.0
    return (vec / norm).tolist()


async def embed_texts(texts: list[str]) -> list[list[float]]:
    api_key = get_setting("llm_api_key")
    base = get_setting("llm_base_url", "https://openrouter.ai/api/v1").rstrip("/")
    model = get_setting("embed_model", "openai/text-embedding-3-small")
    if not api_key:
        return [local_embed(text) for text in texts]

    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    async with httpx.AsyncClient(timeout=60) as client:
        response = await client.post(
            f"{base}/embeddings",
            headers=headers,
            json={"model": model, "input": texts},
        )
        response.raise_for_status()
        data = response.json()["data"]
        data = sorted(data, key=lambda item: item["index"])
        return [item["embedding"] for item in data]


def cosine(a: list[float], b: list[float]) -> float:
    if not a or not b:
        return 0.0
    va = np.array(a, dtype=np.float32)
    vb = np.array(b, dtype=np.float32)
    denom = float(np.linalg.norm(va) * np.linalg.norm(vb)) or 1.0
    return float(np.dot(va, vb) / denom)


def bm25_scores(query: str, docs: list[str]) -> list[float]:
    q_tokens = tokenize(query)
    tokenized = [tokenize(doc) for doc in docs]
    n = len(docs) or 1
    avgdl = sum(len(doc) for doc in tokenized) / n
    df: dict[str, int] = {}
    for doc in tokenized:
        for token in set(doc):
            df[token] = df.get(token, 0) + 1
    scores = []
    k1, b = 1.5, 0.75
    for doc in tokenized:
        score = 0.0
        tf: dict[str, int] = {}
        for token in doc:
            tf[token] = tf.get(token, 0) + 1
        for token in q_tokens:
            if token not in tf:
                continue
            idf = math.log(1 + (n - df.get(token, 0) + 0.5) / (df.get(token, 0) + 0.5))
            freq = tf[token]
            score += idf * (freq * (k1 + 1)) / (freq + k1 * (1 - b + b * (len(doc) / (avgdl or 1))))
        scores.append(score)
    return scores
