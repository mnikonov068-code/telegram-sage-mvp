from __future__ import annotations

from pathlib import Path

from telethon import TelegramClient
from telethon.errors import SessionPasswordNeededError
from .db import DATA_DIR, get_setting, set_setting, upsert_post

SESSION_PATH = DATA_DIR / "sage"


def _client() -> TelegramClient:
    api_id = get_setting("telegram_api_id")
    api_hash = get_setting("telegram_api_hash")
    if not api_id or not api_hash:
        raise RuntimeError("Укажите telegram api_id и api_hash в настройках.")
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    return TelegramClient(str(SESSION_PATH), int(api_id), api_hash)


async def send_code(phone: str) -> dict:
    client = _client()
    await client.connect()
    result = await client.send_code_request(phone)
    set_setting("telegram_phone", phone)
    set_setting("telegram_phone_code_hash", result.phone_code_hash)
    await client.disconnect()
    return {"ok": True}


async def confirm_code(code: str, password: str = "") -> dict:
    client = _client()
    await client.connect()
    try:
        await client.sign_in(
            phone=get_setting("telegram_phone"),
            code=code,
            phone_code_hash=get_setting("telegram_phone_code_hash"),
        )
    except SessionPasswordNeededError:
        if not password:
            await client.disconnect()
            return {"ok": False, "need_password": True}
        await client.sign_in(password=password)
    me = await client.get_me()
    await client.disconnect()
    return {"ok": True, "user": getattr(me, "username", None) or str(me.id)}


def _kind(message) -> str:
    if message.voice:
        return "voice"
    if message.video_note:
        return "video_note"
    if message.video:
        return "video"
    if message.photo:
        return "photo"
    return "text"


async def ingest_channel(channel: str, limit: int = 200) -> dict:
    client = _client()
    await client.connect()
    if not await client.is_user_authorized():
        await client.disconnect()
        raise RuntimeError("Сначала войдите в Telegram через настройки.")

    media_dir = DATA_DIR / "media"
    media_dir.mkdir(parents=True, exist_ok=True)
    saved = 0
    async for message in client.iter_messages(channel, limit=limit):
        text = message.message or ""
        kind = _kind(message)
        media_path = None
        if kind in {"voice", "video", "video_note"}:
            media_path = str(media_dir / f"{message.id}")
            await message.download_media(file=media_path)
        url = f"https://t.me/c/{str(channel).replace('-100', '')}/{message.id}"
        if isinstance(channel, str) and channel.startswith("@"):
            url = f"https://t.me/{channel[1:]}/{message.id}"
        upsert_post(
            {
                "channel": str(channel),
                "message_id": int(message.id),
                "date": message.date.isoformat() if message.date else "",
                "kind": kind,
                "text": text,
                "media_path": media_path,
                "transcript": "",
                "url": url,
                "tags": kind,
            }
        )
        saved += 1
    await client.disconnect()
    return {"saved": saved}
