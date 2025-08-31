from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from typing import List, Union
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

    try:
        article = crud.create_article(
            db, title=title or "", url=url, duration_seconds=duration
        )
        return article
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {e}")


@app.post("/parse-batch", response_model=BatchOut)
async def parse_batch(payload: BatchIn, db: Session = Depends(get_db)):
    async def process(url: str) -> tuple[Union[ArticleOut, None], Union[str, None]]:
        try:
            title, duration = await fetch_title_async(url)
            article = crud.create_article(
                db, title=title or "", url=url, duration_seconds=duration
            )
            return article, None
        except Exception as e:
            return None, f"{url}: {e}"

    processed = await asyncio.gather(*(process(str(url)) for url in payload.urls))

    results = [p[0] for p in processed if p[0] is not None]
    errors = [p[1] for p in processed if p[1] is not None]

    return BatchOut(results=results, errors=errors)


@app.get("/articles", response_model=List[ArticleOut])
def list_all(db: Session = Depends(get_db)):
    return crud.list_articles(db)
