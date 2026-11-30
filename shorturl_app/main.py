import sqlite3
import string
import random
from typing import Optional
from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import BaseModel
from contextlib import contextmanager

app = FastAPI(title="URL Shortener Service", description="Shorten URLs and redirect")

DATABASE = "/app/data/shorturl.db"


class UrlCreate(BaseModel):
    url: str


class UrlStats(BaseModel):
    short_id: str
    full_url: str


def init_db():
    import os
    os.makedirs("/app/data", exist_ok=True)
    with sqlite3.connect(DATABASE) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS urls (
                short_id TEXT PRIMARY KEY,
                full_url TEXT NOT NULL
            )
        """)
        conn.commit()


@contextmanager
def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def generate_short_id(length: int = 6) -> str:
    chars = string.ascii_letters + string.digits
    return ''.join(random.choice(chars) for _ in range(length))


@app.on_event("startup")
def startup():
    init_db()


@app.post("/shorten", response_model=UrlStats, status_code=201)
def shorten_url(data: UrlCreate):
    with get_db() as conn:
        short_id = generate_short_id()
        while conn.execute("SELECT 1 FROM urls WHERE short_id = ?", (short_id,)).fetchone():
            short_id = generate_short_id()

        conn.execute(
            "INSERT INTO urls (short_id, full_url) VALUES (?, ?)",
            (short_id, data.url)
        )
        conn.commit()

        return UrlStats(short_id=short_id, full_url=data.url)


@app.get("/stats/{short_id}", response_model=UrlStats)
def get_stats(short_id: str):
    with get_db() as conn:
        row = conn.execute(
            "SELECT short_id, full_url FROM urls WHERE short_id = ?",
            (short_id,)
        ).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="Short URL not found")
        return UrlStats(short_id=row["short_id"], full_url=row["full_url"])


@app.get("/{short_id}")
def redirect_url(short_id: str):
    with get_db() as conn:
        row = conn.execute(
            "SELECT full_url FROM urls WHERE short_id = ?",
            (short_id,)
        ).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="Short URL not found")
        return RedirectResponse(url=row["full_url"], status_code=302)
