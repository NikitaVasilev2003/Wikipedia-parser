from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from typing import List
import asyncio

from .database import get_db, init_db
from . import crud
from .schemas import ArticleOut, BatchIn, BatchOut
from .wiki import fetch_title, fetch_title_async
from .config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Wikipedia Parser API", lifespan=lifespan)


@app.get("/parse", response_model=ArticleOut)
def parse_single(
    url: str = Query(..., description="Wikipedia URL"), db: Session = Depends(get_db)
):
    try:
        title, duration = fetch_title(url)
    except Exception as e:  # requests errors, etc.
        raise HTTPException(status_code=400, detail=f"Failed to fetch URL: {e}")

    article = crud.create_article(
        db, title=title or "", url=url, duration_seconds=duration
    )
    return article


@app.post("/parse-batch", response_model=BatchOut)
async def parse_batch(payload: BatchIn, db: Session = Depends(get_db)):
    results: List[ArticleOut] = []
    errors: List[str] = []

    async def process(url: str):
        nonlocal results, errors
        try:
            title, duration = await fetch_title_async(url)
            article = crud.create_article(
                db, title=title or "", url=url, duration_seconds=duration
            )
            results.append(article)
        except Exception as e:
            errors.append(f"{url}: {e}")

    await asyncio.gather(*(process(str(url)) for url in payload.urls))

    return BatchOut(results=results, errors=errors)


@app.get("/articles", response_model=List[ArticleOut])
def list_all(db: Session = Depends(get_db)):
    return crud.list_articles(db)
