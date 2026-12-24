from __future__ import annotations

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from .db import all_settings, list_posts, set_setting, upsert_post
from .indexer import rebuild_index, transcribe_pending
from .knowledge import load_kb
from .rag import answer_question
from .telegram_client import confirm_code, ingest_channel, send_code

app = FastAPI(title="Telegram Sage")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class SettingsIn(BaseModel):
    values: dict[str, str]


class LoginIn(BaseModel):
    phone: str


class ConfirmIn(BaseModel):
    code: str
    password: str = ""


class IngestIn(BaseModel):
    channel: str
    limit: int = 200


class ChatIn(BaseModel):
    question: str


class DemoIn(BaseModel):
    channel: str = "demo"


@app.get("/api/health")
def health():
    return {"ok": True}


@app.get("/api/knowledge")
def knowledge():
    return load_kb()


@app.get("/api/settings")
def settings():
    return all_settings()


@app.post("/api/settings")
def save_settings(body: SettingsIn):
    for key, value in body.values.items():
        if value == "***":
            continue
        set_setting(key, value)
    return all_settings()


@app.post("/api/telegram/code")
async def telegram_code(body: LoginIn):
    try:
        return await send_code(body.phone)
    except Exception as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


@app.post("/api/telegram/confirm")
async def telegram_confirm(body: ConfirmIn):
    try:
        return await confirm_code(body.code, body.password)
    except Exception as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


@app.post("/api/ingest")
async def ingest(body: IngestIn):
    try:
        return await ingest_channel(body.channel, body.limit)
    except Exception as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


@app.post("/api/demo")
def demo(body: DemoIn):
    samples = [
        (1, "text", "Если название ролика не обещает результат, зритель пролистает его ещё до просмотра."),
        (2, "voice", "Однажды канал рос, пока автор не убрал CTA. Без следующего шага просмотры не превращались в заявки."),
        (3, "video", "Регулярность важнее редких идеальных выпусков: два ролика в неделю держат алгоритм лучше одного хита."),
    ]
    for message_id, kind, text in samples:
        upsert_post(
            {
                "channel": body.channel,
                "message_id": message_id,
                "date": "2026-01-01T00:00:00",
                "kind": kind,
                "text": text if kind == "text" else "",
                "media_path": "",
                "transcript": "" if kind == "text" else text,
                "url": f"https://t.me/{body.channel}/{message_id}",
                "tags": kind,
            }
        )
    return {"saved": len(samples)}


@app.post("/api/transcribe")
async def transcribe():
    return await transcribe_pending()


@app.post("/api/index")
async def index():
    return await rebuild_index()


@app.post("/api/chat")
async def chat(body: ChatIn):
    return await answer_question(body.question)


@app.get("/api/posts")
def posts(q: str = ""):
    return list_posts(q)
