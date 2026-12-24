from app.chunking import chunk_text
from app.embeddings import bm25_scores, local_embed
from app.rag import extractive_answer
from app.search import rrf_fuse


def test_short_post_is_one_chunk():
    chunks = chunk_text("Короткий пост про канал.")
    assert len(chunks) == 1
    assert chunks[0]["start_char"] == 0


def test_long_post_overlaps():
    text = "слово " * 400
    chunks = chunk_text(text)
    assert len(chunks) > 1
    assert chunks[1]["start_char"] < 1000


def test_rrf_prefers_item_in_both_lists():
    fused = rrf_fuse([[0, 1], [0, 2]], k=60)
    assert fused[0][0] == 0


def test_local_embed_is_stable():
    assert local_embed("просмотры") == local_embed("просмотры")
    assert len(local_embed("просмотры")) == 256


def test_bm25_finds_matching_doc():
    scores = bm25_scores("регулярность роликов", ["про погоду", "регулярность роликов держит алгоритм"])
    assert scores[1] > scores[0]


def test_extractive_answer_keeps_citation():
    result = extractive_answer(
        "как расти",
        [{"text": "Два ролика в неделю.", "url": "https://t.me/demo/3", "timecode": None, "message_id": 3}],
    )
    assert "https://t.me/demo/3" in result["answer"]
    assert result["citations"][0]["message_id"] == 3
