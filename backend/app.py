import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import psycopg

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://appuser:apppassword@db:5432/appdb"
)


def get_connection():
    return psycopg.connect(DATABASE_URL, autocommit=True)


def init_db() -> None:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS items (
                    id SERIAL PRIMARY KEY,
                    title TEXT NOT NULL
                );
                """
            )


@asynccontextmanager
async def lifespan(app: FastAPI):
    if os.getenv("SKIP_DB_INIT") != "1":
        init_db()
    yield


app = FastAPI(title="3-Tier Microservices API", lifespan=lifespan)


class ItemIn(BaseModel):
    title: str


@app.get("/api/health")
def health_check():
    return {"status": "healthy"}


@app.get("/api/items")
def list_items():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id, title FROM items ORDER BY id DESC;")
            rows = cur.fetchall()
    return [{"id": r[0], "title": r[1]} for r in rows]


@app.post("/api/items", status_code=201)
def create_item(item: ItemIn):
    clean_title = item.title.strip()
    if not clean_title:
        raise HTTPException(status_code=400, detail="Title cannot be empty")
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO items (title) VALUES (%s) RETURNING id, title;",
                (clean_title,),
            )
            row = cur.fetchone()
    return {"id": row[0], "title": row[1]}
