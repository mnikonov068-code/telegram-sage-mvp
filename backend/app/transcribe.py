from __future__ import annotations

from pathlib import Path

import httpx

from .db import get_setting


async def transcribe_file(path: str) -> tuple[str, str | None]:
    file_path = Path(path)
    if not file_path.exists():
        return "", None

    api_key = get_setting("whisper_api_key") or get_setting("llm_api_key")
    base = get_setting("whisper_base_url", "https://api.openai.com/v1").rstrip("/")
    if api_key:
        async with httpx.AsyncClient(timeout=180) as client:
            with file_path.open("rb") as handle:
                response = await client.post(
                    f"{base}/audio/transcriptions",
                    headers={"Authorization": f"Bearer {api_key}"},
                    files={"file": (file_path.name, handle)},
                    data={"model": get_setting("whisper_model", "whisper-1"), "response_format": "verbose_json"},
                )
            if response.status_code < 400:
                payload = response.json()
                text = payload.get("text") or ""
                segments = payload.get("segments") or []
                timecode = None
                if segments:
                    start = int(segments[0].get("start") or 0)
                    timecode = f"{start // 60:02d}:{start % 60:02d}"
                return text, timecode

    try:
        from faster_whisper import WhisperModel  # type: ignore
    except Exception:
        return f"[нет транскрипта: установите faster-whisper или укажите Whisper API] {file_path.name}", None

    model = WhisperModel(get_setting("whisper_local_model", "small"), device="cpu")
    segments, _ = model.transcribe(str(file_path), language="ru")
    parts = []
    first = None
    for segment in segments:
        if first is None:
            first = int(segment.start)
        parts.append(segment.text.strip())
    timecode = f"{first // 60:02d}:{first % 60:02d}" if first is not None else None
    return " ".join(parts).strip(), timecode
