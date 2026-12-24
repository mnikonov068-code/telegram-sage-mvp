from __future__ import annotations

import json
import sqlite3
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
DB_PATH = DATA_DIR / "sage.db"


def connect() -> sqlite3.Connection:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS posts (
            id INTEGER PRIMARY KEY,
            channel TEXT NOT NULL,
            message_id INTEGER NOT NULL,
            date TEXT,
            kind TEXT NOT NULL,
            text TEXT NOT NULL,
            media_path TEXT,
            transcript TEXT,
            url TEXT,
            tags TEXT,
            UNIQUE(channel, message_id)
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS chunks (
            id INTEGER PRIMARY KEY,
            post_id INTEGER NOT NULL,
            text TEXT NOT NULL,
            start_char INTEGER,
            timecode TEXT,
            embedding TEXT,
            FOREIGN KEY(post_id) REFERENCES posts(id)
        )
        """
    )
    conn.commit()
    return conn


def get_setting(key: str, default: str = "") -> str:
    with connect() as conn:
        row = conn.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
        return row["value"] if row else default


def set_setting(key: str, value: str) -> None:
    with connect() as conn:
        conn.execute(
            "INSERT INTO settings(key, value) VALUES(?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (key, value),
        )
        conn.commit()


def all_settings() -> dict:
    with connect() as conn:
        rows = conn.execute("SELECT key, value FROM settings").fetchall()
    hidden = {"telegram_session"}
    return {row["key"]: ("***" if row["key"] in hidden and row["value"] else row["value"]) for row in rows}


def upsert_post(post: dict) -> int:
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO posts(channel, message_id, date, kind, text, media_path, transcript, url, tags)
            VALUES(:channel, :message_id, :date, :kind, :text, :media_path, :transcript, :url, :tags)
            ON CONFLICT(channel, message_id) DO UPDATE SET
                date=excluded.date, kind=excluded.kind, text=excluded.text,
                media_path=excluded.media_path, transcript=excluded.transcript,
                url=excluded.url, tags=excluded.tags
            """,
            post,
        )
        row = conn.execute(
            "SELECT id FROM posts WHERE channel = ? AND message_id = ?",
            (post["channel"], post["message_id"]),
        ).fetchone()
        conn.commit()
        return int(row["id"])


def list_posts(query: str = "") -> list[dict]:
    sql = "SELECT * FROM posts"
    args: tuple = ()
    if query:
        sql += " WHERE text LIKE ? OR transcript LIKE ? OR tags LIKE ?"
        like = f"%{query}%"
        args = (like, like, like)
    sql += " ORDER BY id DESC"
    with connect() as conn:
        return [dict(row) for row in conn.execute(sql, args).fetchall()]


def posts_for_index() -> list[dict]:
    with connect() as conn:
        return [dict(row) for row in conn.execute("SELECT * FROM posts ORDER BY id").fetchall()]


def replace_chunks(chunks: list[dict]) -> None:
    with connect() as conn:
        conn.execute("DELETE FROM chunks")
        conn.executemany(
            "INSERT INTO chunks(post_id, text, start_char, timecode, embedding) VALUES(:post_id, :text, :start_char, :timecode, :embedding)",
            chunks,
        )
        conn.commit()


def list_chunks() -> list[dict]:
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT chunks.*, posts.url, posts.message_id, posts.channel, posts.kind, posts.date
            FROM chunks JOIN posts ON posts.id = chunks.post_id
            """
        ).fetchall()
    result = []
    for row in rows:
        item = dict(row)
        item["embedding"] = json.loads(item["embedding"] or "[]")
        result.append(item)
    return result
